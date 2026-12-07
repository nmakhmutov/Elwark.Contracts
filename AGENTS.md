# Elwark Contracts

**Форматы:** обязательна [общая политика v1](../AGENTS.md#собственные-форматы-до-выпуска); локальные правила не могут её отменить.

The single source of truth for internal gRPC contracts of Elwark: Identity, Folio, Fit and (planned) Billing. The
repository holds `.proto` schemas and a schema-only Buf CI job. The proto files are the only catalog of services, RPCs
and fields; there is no separate hand-maintained catalog.

Read before any work: [../ELWARK-MIGRATION.md](../ELWARK-MIGRATION.md) (sections 2.4, 4.1 and step M01; it wins over
any local document), then [docs/MIGRATION.md](docs/MIGRATION.md) (tasks K0-K3) and [README.md](README.md). Docs are
written in Russian. Start implementation only on an explicit owner command such as "execute K1.1" and stop at the
boundary of the requested step.

## Layout

- `proto/elwark/<service>/.../v1/` - schemas: `common`, `identity/{accounts,admin,events,messaging,security}`,
  `folio/admin`, `fit/admin`; `billing/{v1,events/v1,admin/v1}` is prepared locally for K1.4. Package matches
  the directory; `.v1` is the protocol major.
- `buf.yaml` (lint STANDARD, breaking FILE), `VERSION`, `CHANGELOG.md`, `CODEOWNERS`,
  `.github/workflows/contracts.yml` (one job: `buf format`, `buf lint`, `buf build`).

Consumers generate code in their own repositories (.NET 11, Grpc.Tools) and test interaction on test stands.

## Commands

All commands run with a timeout. Use Buf 1.75.0, the version pinned in the workflow.

```sh
brew install bufbuild/buf/buf
buf --version
timeout 120 buf format --diff --exit-code
timeout 120 buf lint
timeout 120 buf build
```

`buf breaking` is not a CI gate under the owner v1 policy. Only an explicit owner decision can re-enable it; tags do not do so.

## Schema change rule

Schema change -> review by the owner -> release (tag) -> consumer pin PR. Consumers never copy proto files and never
build against a branch or `update --remote`.

- Never use `reserved` in proto files. Number message fields consecutively from 1 in declaration order, including fields in `oneof`; after deletion, renumber the remaining fields. Number enum values consecutively from 0, starting with `UNSPECIFIED`.
- Changes update the current `.v1` in place; compatibility-only packages and dual support are not required. Coordinate producer and consumer semantics. Zero enum values are `UNSPECIFIED`.
- A PR contains the schema diff, a semantic changelog entry (limits, permission mapping, deadlines, errors) in the
  same change. Buf does not check permissions, TTLs or semantics: they go into the
  review notes.
- AccountId on the wire is a decimal string (`elwark.common.v1.AccountId`), never a JSON/JavaScript number. No emails,
  addresses, tokens or raw provider payloads in schemas.

## Release procedure

1. Changes are reviewed, including semantic notes and consumer coordination. The owner merges a change to `VERSION` into `master` to authorize publication.
2. After schema checks pass, CI creates the annotated `vX.Y.Z` tag at the exact checked commit and a GitHub Release. Existing tags are never moved or reused; the owner protects them in hosting. Only the publish job has `contents: write`.
3. Installing the workflow does not release the current version; the first automatic release requires a subsequent `VERSION` change on `master`. The first release still requires the pending L0 decisions and Billing review.
4. Consumers update their `contracts/` pins in separate PRs. Events created by `GITHUB_TOKEN` do not start downstream workflows; future automation needs separate integration and credentials. Agents do not tag, push, or change the index directly.

## Rules for proto and docs here

- Proto files are formatted by `buf format`; no comments are added to files you write or change.
- Docs are in Russian.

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

Creating or pushing a tag and `git submodule add` change the index or remote: agents do not run them. The authorized release workflow publishes tags after a reviewed `VERSION` change; the owner runs submodule commands. Work in the current branch as uncommitted changes; the owner commits and pushes. Do not alter the index or history.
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
- Run `dotnet` plainly, exactly as the commands in this file: `timeout <seconds> dotnet <command> <path>`. Nothing
  else: no environment prefixes, no `HOME`, `DOTNET_CLI_HOME`, `NUGET_PACKAGES` or other `DOTNET_*`/`NUGET_*`
  variables, no extra setup commands. If `dotnet` cannot write to the home directory (a sandbox), stop and ask the
  owner to allow it; never redirect it. A `deviceid` file or a `.nuget/`, `.local/` or `Library/` folder inside a
  repository means this rule was broken: delete it, never commit it.
  Commands quoted in acceptance logs and reports are history: never copy their flags or variables.
- Do not copy the whole project without a concrete need. Secrets never go into sources or docs.
