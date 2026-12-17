# Platform engineering autonomy

This is the standing Owner mandate for `norskallstars-platform`. Use
[AGENTS.md](AGENTS.md) for startup and verification, [PROJECT_STATE.md](PROJECT_STATE.md)
for product authority, and [TASKS.md](TASKS.md) for current delivery scope.

## Authorized operations

- Design, implement, refactor and document within approved Platform scope.
  Install required user-space tooling and dependencies using project pins.
  Diagnose failures, fix them and advance independent work while another item is blocked.
- Manage Platform's own isolated Git worktrees and feature branches. Fetch,
  merge main into a feature branch or rebase with history preserved, run tests
  and builds, commit, and update existing PRs with reviewed public-safe changes.
  Remove an owned temporary worktree only after verifying needed changes and
  commits are preserved. Preserve uncommitted changes and history. Forced removal
  of another person's worktree and uncontrolled force pushes are prohibited.
  Check current status and CI. Existing sandbox and native approvals apply.
  Owner review and mandatory checks remain required for PR merge.
- Run builds, tests, validators and local servers. Manage this project's containers,
  Compose, images, local processes, reversible development migrations and isolated
  test environments with synthetic data.
- Start, stop and recover installed Docker Engine, PostgreSQL, Redis and Ollama
  when needed. Check neighboring workloads before affecting shared services.
  Previously authorized routine service commands may use sudo where available.
  Stop at password prompts and leave authentication and privileges to the operator.
- Maintain documentation, roadmap, ADRs and engineering checkpoints. Changes to
  the principal stack, product requirements, content visibility or security baseline
  require the applicable Owner decision.

## Approval boundaries

Obtain explicit Owner approval for irreversible data loss, removing persistent
data, volumes, backups or Codespaces, deploying or publishing releases, exposing
private data, changing repository settings or visibility, new paid services and
system administration beyond the routine service grant. Preserve archive refs
and recovery databases. Avoid history rewrites and remote ref deletion without
specific authorization. Apply [confidentiality rules](docs/security/confidentiality.md)
to every public artifact.

Phase authorization, pedagogical rules, contract revisions and controlled content
handoffs remain governed by their approved sources. The
[joint Experience adoption record](docs/experience/experience-1.1-platform-adoption.md)
tracks the authorized scope and gates for PR #43. Platform consumes approved
public handoffs. Corpus and AgentRelay have separate mandates, checkouts,
authorization, goals and evidence.

## Runtime and continuity

The mandate records project consent. Codex sandbox and approval settings govern
tool execution. OS permissions, sudo and Windows elevation govern host access.
GitHub and connected tools enforce their own account scopes. Use existing runtime
permissions and keep credentials local. Coordinate any shared Codex configuration
change through AgentRelay or a designated writer.

Use `norskallstars-platform` as the stable project identifier. Record changing
thread IDs in local operator state when useful. Coordinate a single writer per
worktree through AgentRelay or an explicit transfer. A parallel writer needs a
separate worktree and branch. Keep inter-project requests to approved public-safe
contract material and treat files from other projects as inputs only after normal
receiving approval.

Update the goal and handover after significant results, architecture decisions
and blocker changes, before risky migrations or session transfers, and when
context or quota exhaustion is visible. Commit safe checkpoints incrementally.
Put detailed or host-specific evidence in local storage and record sanitized
results with dates and source revisions here. A fresh session reconciles observed
state with the checkpoint before resuming.
