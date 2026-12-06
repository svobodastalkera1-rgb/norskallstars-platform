"""Shared synthetic vectors exercised through the operator import entry point."""

import hashlib
import json
import zipfile
from pathlib import Path
from unittest.mock import Mock

import pytest
import test_course_packages
from sqlalchemy import func, select
from test_course_packages import mutate, payload, zipped

from norskallstars_backend.course_packages.archive import BoundaryError
from norskallstars_backend.course_packages.models import CourseRelease, ReleaseAsset, ReleaseEvent
from norskallstars_backend.course_packages.service import import_package, publish_release
from norskallstars_backend.course_packages.validation import (
    EXPERIENCE_11_SHA256,
    SEMANTIC_ADDENDUM_101_SHA256,
    ExperienceBinding,
)
from norskallstars_backend.storage import LocalObjectStorage

release_db = test_course_packages.release_db

VECTORS = Path(__file__).with_name("experience-11-vectors.json")
CASES = {case["id"]: case for case in json.loads(VECTORS.read_bytes())["cases"]}
LESSON = "lessons/fixture.lesson.signal.json"
OPERATOR = {"actor": "test-operator", "approval": "synthetic-test"}


def binding(raw: bytes) -> ExperienceBinding:
    return ExperienceBinding(
        hashlib.sha256(raw).hexdigest(), EXPERIENCE_11_SHA256, SEMANTIC_ADDENDUM_101_SHA256
    )


def test_reviewed_source_bytes():
    repo = Path(__file__).resolve().parents[3]
    sources = {
        repo / "docs/product-world/experience-contract-1.1.md": EXPERIENCE_11_SHA256,
        repo / "docs/experience/course-package-semantic-addendum-1.0.1.md": (
            SEMANTIC_ADDENDUM_101_SHA256
        ),
        VECTORS: "52e6d716b1476f2aac8ee5c5d782d3d88ece5da6f5d2bc6cb3a14e6a87afb720",
    }
    for source, digest in sources.items():
        assert hashlib.sha256(source.read_bytes()).hexdigest() == digest


@pytest.mark.parametrize("markers", CASES["late-invalid"]["variants"])
async def test_invalid_late_marker_does_not_enter_write_transaction(markers):
    data = payload()

    def mark(doc):
        doc["blocks"][0].update(content_scope="practice", episode_start=False)
        doc["blocks"][-1].update(markers)

    mutate(data, LESSON, mark)
    raw = zipped(data)
    database, storage = Mock(), Mock()
    with pytest.raises(BoundaryError, match="semantic_(scope|start)"):
        await import_package(database, storage, raw, experience_binding=binding(raw), **OPERATOR)
    database.transaction.assert_not_called()
    assert not storage.mock_calls


@pytest.mark.parametrize(
    ("target", "error"),
    [
        ("asset", "component_schema"),
        ("metadata", "semantic_marker_target"),
        ("block_child", "semantic_marker_target"),
    ],
)
async def test_global_marker_does_not_enter_write_transaction(target, error):
    data = payload()

    def mark(doc):
        if target == "block_child":
            doc["blocks"][0]["extra_context"] = {"content_scope": "canonical"}
        else:
            record = doc["assets"][0] if target == "asset" else doc["metadata"]
            record["content_scope"] = "canonical"

    mutate(data, LESSON if target == "block_child" else "course.json", mark)
    raw = zipped(data)
    database, storage = Mock(), Mock()
    with pytest.raises(BoundaryError, match=error):
        await import_package(database, storage, raw, experience_binding=binding(raw), **OPERATOR)
    database.transaction.assert_not_called()
    assert not storage.mock_calls


async def test_joint_binding_requires_exact_structural_schema_version():
    data = marked_package("presence")
    mutate(data, "manifest.json", lambda doc: doc.update(schema_version="1.0.1"))
    raw = zipped(data)
    database, storage = Mock(), Mock()
    with pytest.raises(BoundaryError, match="unsupported_schema"):
        await import_package(database, storage, raw, experience_binding=binding(raw), **OPERATOR)
    database.transaction.assert_not_called()
    assert not storage.mock_calls


POSITIVE_CASES = ["presence", "reset-independent", "scope-isolated", "repeated-activity"]


def marked_package(case):
    data = payload()
    markers = CASES[case]["markers"]

    def mark(doc):
        if case == "repeated-activity":
            block = doc["blocks"][-1]
            doc["blocks"].append(
                {**block, "block_id": "synthetic.repeat", "order": block["order"] + 1}
            )
            targets = doc["blocks"][-2:]
        else:
            targets = doc["blocks"][: len(markers)]
        for block, values in zip(targets, markers, strict=True):
            block.update(values)

    mutate(data, LESSON, mark)
    return data


@pytest.mark.parametrize("case", POSITIVE_CASES)
async def test_valid_markers_reach_write_boundary(case):
    raw = zipped(marked_package(case))
    database, storage = Mock(), Mock()
    database.transaction.side_effect = RuntimeError("write boundary")
    with pytest.raises(RuntimeError, match="write boundary"):
        await import_package(database, storage, raw, experience_binding=binding(raw), **OPERATOR)
    database.transaction.assert_called_once_with()
    assert not storage.mock_calls


@pytest.mark.integration
@pytest.mark.parametrize("case", POSITIVE_CASES)
async def test_opted_in_import_and_exact_retry(release_db, tmp_path, case):
    data = marked_package(case)
    storage = LocalObjectStorage(tmp_path, 32 << 20)
    raw = zipped(data)
    accepted = binding(raw)
    rid = await import_package(release_db, storage, raw, experience_binding=accepted, **OPERATOR)
    assert (
        await import_package(release_db, storage, raw, experience_binding=accepted, **OPERATOR)
        == rid
    )
    repacked = zipped(data, zipfile.ZIP_DEFLATED)
    with pytest.raises(BoundaryError, match="version_conflict"):
        await import_package(
            release_db, storage, repacked, experience_binding=binding(repacked), **OPERATOR
        )
    with pytest.raises(BoundaryError, match="version_conflict"):
        await import_package(release_db, storage, raw, **OPERATOR)
    wrong = ExperienceBinding(accepted.archive_sha256, accepted.experience_sha256, "0" * 64)
    with pytest.raises(BoundaryError, match="semantic_binding"):
        await import_package(release_db, storage, raw, experience_binding=wrong, **OPERATOR)
    with pytest.raises(BoundaryError, match="semantic_delivery_unavailable"):
        await publish_release(release_db, rid, storage=storage, **OPERATOR)
    async with release_db.transaction() as session:
        row = await session.get(CourseRelease, rid)
        assert row.semantic_documents == accepted.accepted_documents(accepted.archive_sha256)
        assert row.archive_digest == accepted.archive_sha256
        assert row.documents[LESSON]["blocks"] == json.loads(data[LESSON])["blocks"]
        assert row.state == "staged"
        assert await session.scalar(select(func.count()).select_from(CourseRelease)) == 1
        assert await session.scalar(select(func.count()).select_from(ReleaseEvent)) == 1
        assert await session.scalar(select(func.count()).select_from(ReleaseAsset)) > 0


@pytest.mark.integration
async def test_legacy_import_remains_unbound(release_db, tmp_path):
    data = payload()
    mutate(data, LESSON, lambda doc: doc["blocks"][0].update(content_scope="ignored"))
    raw = zipped(data)
    storage = LocalObjectStorage(tmp_path, 32 << 20)
    rid = await import_package(release_db, storage, raw, **OPERATOR)
    assert (
        await import_package(release_db, storage, zipped(data, zipfile.ZIP_DEFLATED), **OPERATOR)
        == rid
    )
    async with release_db.transaction() as session:
        row = await session.get(CourseRelease, rid)
        assert row.semantic_documents is None
        assert row.documents[LESSON]["blocks"][0]["content_scope"] == "ignored"
