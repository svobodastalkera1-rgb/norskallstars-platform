"""Experience projection and synthetic boundary regressions; no private material."""

from contextlib import asynccontextmanager
from copy import deepcopy
from unittest.mock import AsyncMock, Mock
from uuid import uuid4

import pytest
from experience_fixture import experience_payload
from test_course_packages import zipped
from test_learning import documents, synthetic_policy

from norskallstars_backend.course_packages.catalog import PublishedContent
from norskallstars_backend.course_packages.validation import (
    EXPERIENCE_11_SHA256,
    SEMANTIC_ADDENDUM_101_SHA256,
    ExperienceBinding,
    validate_archive,
)
from norskallstars_backend.learning.service import Learning, LearningError


def test_synthetic_experience_remains_release_ineligible():
    package = validate_archive(zipped(experience_payload()))
    assert package.manifest["release_eligible"] is False
    assert package.documents["course.json"]["metadata"]["fixture"] is True
    assert len([n for n in package.documents if n.startswith("lessons/")]) == 3


def test_safe_stimulus_projection_never_copies_authoring_metadata():
    docs = documents(experience_payload())
    docs["course.json"]["assets"][0].update(
        source_ref="private-sentinel", speaker_notes=["private-sentinel"]
    )
    content = PublishedContent(uuid4(), "fixture.course", "1.0.0", docs)
    service = Learning(Mock(), Mock())
    activity = service.activity_view(
        content, synthetic_policy(docs), "fixture.activity.choose", include_media=True
    )
    assert activity.stimuli[0].asset_id == "fixture.asset.garden"
    assert "private-sentinel" not in activity.model_dump_json()
    assert "accepted_answers" not in activity.model_dump_json()
    assert (
        service.activity_view(content, synthetic_policy(docs), "fixture.activity.choose").stimuli
        == []
    )
    bad = deepcopy(content.documents)
    bad["activities/fixture.activity.choose.json"]["stimulus_refs"] = ["foreign.asset"]
    with pytest.raises(LearningError):
        service.activity_view(
            PublishedContent(uuid4(), "other", "1", bad),
            synthetic_policy(docs),
            "fixture.activity.choose",
            include_media=True,
        )


def test_transcript_preserves_explicit_audio_association_and_block_precedence():
    docs = documents(experience_payload())
    audio = next(a for a in docs["course.json"]["assets"] if a["type"] == "audio")
    audio["transcript"] = "Synthetic approved asset transcript"
    audio["speaker_notes"] = ["private-sentinel"]
    content = PublishedContent(uuid4(), "fixture.course", "1.0.0", docs)
    service = Learning(Mock(), Mock())
    block = {"type": "audio", "asset_ref": audio["asset_id"]}
    assert service.block_transcript(content, block) == "Synthetic approved asset transcript"
    assert (
        service.block_transcript(content, {**block, "transcript": "Explicit block"})
        == "Explicit block"
    )
    assert service.block_transcript(content, {"type": "text"}) is None
    with pytest.raises(LearningError):
        service.block_transcript(content, {**block, "asset_ref": "foreign.asset"})


@pytest.mark.parametrize("role", ["stimulus", "transcript"])
def test_repeated_media_cannot_amplify_the_lesson_projection(role):
    docs = documents(experience_payload())
    audio = next(a for a in docs["course.json"]["assets"] if a["type"] == "audio")
    # Each authored string remains within the existing ingestion limit.
    audio["transcript"] = "Synthetic " + "x" * 16000
    lesson = docs["lessons/fixture.lesson.signal.json"]
    if role == "stimulus":
        template = docs["activities/fixture.activity.choose.json"]
        lesson["activity_refs"] = []
        for i in range(40):
            aid = f"synthetic.task{i}"
            docs[f"activities/{aid}.json"] = {
                **template,
                "activity_id": aid,
                "stimulus_refs": [audio["asset_id"]],
            }
            lesson["activity_refs"].append(aid)
    else:
        lesson["blocks"] = [
            {
                "block_id": f"synthetic.audio{i}",
                "type": "audio",
                "order": i,
                "asset_ref": audio["asset_id"],
            }
            for i in range(40)
        ]
    content = PublishedContent(uuid4(), "fixture.course", "1.0.0", docs)
    with pytest.raises(LearningError) as failure:
        Learning(Mock(), Mock()).check_media_budget(content, lesson)
    assert failure.value.status == 413


@pytest.mark.parametrize("opted_in", [False, True])
async def test_lesson_projects_markers_only_for_bound_release(opted_in):
    docs = documents(experience_payload())
    lid = "fixture.lesson.signal"
    blocks = docs[f"lessons/{lid}.json"]["blocks"]
    blocks[0]["episode_start"] = False
    blocks[-1].update(content_scope="practice", episode_start=True)
    release_id = uuid4()
    digest = "a" * 64
    binding = ExperienceBinding(digest, EXPERIENCE_11_SHA256, SEMANTIC_ADDENDUM_101_SHA256)
    content = PublishedContent(
        release_id,
        "fixture.course",
        "1.0.0",
        docs,
        binding.accepted_documents(digest) if opted_in else None,
    )

    @asynccontextmanager
    async def transaction():
        yield Mock()

    service = Learning(Mock(transaction=transaction), Mock())
    service.owned = AsyncMock()
    service.context = AsyncMock(return_value=(content, None, synthetic_policy(docs)))
    service.progress = AsyncMock(return_value={})
    service.available = Mock(return_value=True)
    view = (await service.lesson(Mock(), uuid4(), lid)).model_dump(mode="json")
    keys = {"episode_start", "content_scope"}
    actual = [{k: v for k, v in block.items() if k in keys} for block in view["blocks"]]
    expected = [{k: v for k, v in block.items() if k in keys} for block in blocks]
    assert actual == (expected if opted_in else [{} for _ in blocks])
    assert view["blocks"][0].get("episode_start") is (False if opted_in else None)
