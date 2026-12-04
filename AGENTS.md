# Elwark Contracts

The single source of truth for internal gRPC contracts of Elwark: Identity, Folio, Fit and (planned) Billing. The
repository holds only the `.proto` schemas and the shared communication document `docs/RPC.md`, plus a minimal schema
check (`buf.yaml` and one CI job). No runtime, no tests, no generators, no secrets, no business logic.

Read before any work: [../ELWARK-MIGRATION.md](../ELWARK-MIGRATION.md) (sections 2.4, 4.1 and step M01; it wins over
any local document), then [docs/MIGRATION.md](docs/MIGRATION.md) (tasks K0-K3) and [README.md](README.md). Docs are
written in Russian. Start implementation only on an explicit owner command such as "execute K1.1" and stop at the
boundary of the requested step.

## Layout

- `proto/elwark/<service>/.../v1/` - schemas: `common`, `identity/{accounts,admin,events,messaging,security}`,
  `folio/admin`, `fit/admin`; `billing/{v1,events/v1,admin/v1}` is added by task K1.4. Package matches
  the directory; `.v1` is the protocol major.
- `docs/RPC.md` - the shared communication document, maintained by hand; it must match `proto/` exactly.
- `buf.yaml` (lint STANDARD, breaking FILE), `VERSION`, `CHANGELOG.md`, `CODEOWNERS`,
  `.github/workflows/contracts.yml` (one job: `buf format`, `buf lint`, `buf breaking`).

There are no tests, fixtures, smoke projects, generators or toolchain files here. Consumers generate code in their own
repositories (.NET 11, Grpc.Tools) and test interaction on test stands.

## Commands

All commands run with a timeout. Buf must be 1.75.0 (the version pinned in the workflow); it is **not installed on this
machine now**, so the owner runs the checks elsewhere or installs it first.

```sh
brew install bufbuild/buf/buf
buf --version
timeout 120 buf format --diff --exit-code
timeout 120 buf lint
timeout 120 buf breaking --against '.git#tag=<latest v* tag>'
```

`buf breaking` is skipped while no release tag exists. After the first tag, `--against` is the previous release tag.

## Schema change rule

Schema change -> review by the owner -> release (tag) -> consumer pin PR. Consumers never copy proto files and never
build against a branch or `update --remote`.

- Every change keeps wire compatibility after the first tag: no tag or enum value reuse, removed fields get `reserved`,
  incompatible semantics go to a new `.vN` package with server-first rollout. Zero enum values are `UNSPECIFIED`.
- A PR contains the schema diff, a semantic changelog entry (limits, permission mapping, deadlines, errors) and the
  hand-updated `docs/RPC.md` in the same change. Buf does not check permissions, TTLs or semantics: they go into the
  review notes.
- AccountId on the wire is a decimal string (`elwark.common.v1.AccountId`), never a JSON/JavaScript number. No emails,
  addresses, tokens or raw provider payloads in schemas.

## Release procedure

1. Changes merged after review; `VERSION` equals the tag to publish (`vX.Y.Z`).
2. `buf format`, `buf lint`, `buf breaking` pass; CI is green on the commit.
3. The agent prepares the release (version bump, changelog, exact tag and push commands) and stops. The owner creates
   and pushes the tag `vX.Y.Z`; the agent never tags or pushes. Tags are never moved or reused; the owner protects them
   in hosting.
4. Consumers then update the `contracts/` submodule pin to the tag, each in its own PR. For every consumer the agent
   prepares the `.gitmodules` content and the exact `git submodule add` commands and stops; the owner runs them.

## Rules for proto and docs here

- Proto files are formatted by `buf format`; no comments are added to files you write or change.
- Docs are in Russian; `docs/RPC.md` lists every service and RPC of the current proto files.

## Shared rules (same in every folder AGENTS.md)

### Authority

- The owner's newest instruction overrides older documents. Owner decisions are logged in
  `../ELWARK-MIGRATION.md` (section 7) and reflected in `docs/MIGRATION.md`.
- If a requirement is unclear or contradicts another, ask; never guess.
- The work queue is the K-plan in `docs/MIGRATION.md` and the M-steps of `../ELWARK-MIGRATION.md`. After a task, add the log entry
  described in section 7 of that file and report to the owner.

### Git

Without a direct instruction from the owner, never:

- create branches or worktrees (`git branch`, `git switch -c`, `git checkout -b`, `git worktree`);
- commit (`git commit`, including `--amend`, merge and revert commits);
- push (`git push` in any form).

Creating or pushing a tag and `git submodule add` change the index or remote: the agent prepares the exact commands and the owner runs them. Work in the current branch as uncommitted changes; the owner commits and pushes. Do not alter the index or history.
The repository already exists; never run a nested `git init`.

### Communication

- Reply to the owner only in Russian, without mixed English prose. UI labels go in «ёлочки»; identifiers, paths and
  commands stay as they are. Briefs to subagents may be in English.
- Ask the owner one question at a time.
- Before each stage, say briefly what will be done; after it, run the relevant test suites with a timeout and report.
- Do not call usage tools, measure usage or report percentages; no automatic pause at a threshold.

### Delegation and models

- All implementation and review work runs through subagents. The session model is the orchestrator: it plans, briefs,
  merges results and talks to the owner; it does not write the code itself.
- Implementation and tests go to the model one tier **below** the orchestrator. Review goes to a model of the
  orchestrator's tier. Only for a truly critical change (schema changes that break wire compatibility, release tags) may the
  review go one tier **above**; do not use it for routine work.
- Tiers, highest first. Claude: Fable -> Opus -> Sonnet -> Haiku. Codex: Astra -> Sol -> Terra. Example: a session on
  Opus has Sonnet implement and Opus review, Fable only for critical reviews; a session on Sol has Terra implement and
  Sol review, Astra only for rare complex cases.
- At most three code-writing agents at a time (documentation and analysis agents do not count). One agent implements
  and tests; a different, independent agent reviews.
- Repeat the mandatory rules of this file in every brief, including the model tier rule for any nested delegation.
- Parallel agents work in non-overlapping areas, each in its own temporary copy of the repository for builds and tests;
  a shared file belongs to one agent until handed over. Results come back as diffs and are merged with a three-way
  `git merge-file` (base -> copy -> main); resolve conflicts by hand.
- An agent's report, in Russian: changed files, what changed, commands and results, what is not done.

### Code (all languages)

- Never add comments to code you write or change, tests included (`//`, `/* */`, `///`, `@* *@`, `<!-- -->`, CSS/JS
  comments). Keep existing comments you did not write. Check the diff before reporting.
- A `return` on its own line that follows other statements in its block gets one blank line above it. Exceptions: it is
  the first statement of the block, the body of a brace-less `if`/`else`/loop, a `case`/`default` statement, or a
  one-line guard `if (x) return y;`.
- Tests: Arrange/Act/Assert, one act per test, no logic, no magic values. Delete empty tests and tests that assert
  nothing. Test names and other language conventions follow this file's sections.
- Every test run has a timeout. Verify the affected behavior; do not rerun finished suites without a reason.
- Do not copy the whole project without a concrete need. Secrets never go into sources or docs.
