# Elwark Contracts

Canonical internal gRPC schemas. Consumers generate code at build time.
[Queue](../Elwark.Folio/docs/tasks/ROADMAP.md)

## Working rules

- Latest owner instruction wins. Ask about conflicts or ambiguity, one question at a time. Reply in Russian.
  Preserve commands, identifiers and paths. Keep secrets out of code, docs, images and logs.
- Direct approval required for branches, worktrees, index changes, commits, pushes and stashes. No nested repos.
  Restore via `git show HEAD:path > path`.
- Always `timeout <seconds> <command>`. No env prefixes, redirected homes, `sed -i`, backups or stray files.
  Stop and ask on write denial.
- No new code comments in any language. Keep others' comments. Blank line before standalone `return` after
  statements except braceless branches/loops, cases and one-line guards.
- Handle analysis and docs directly. For code delegate implementation and tests to one writer one tier down.
  Coordinator independently reviews the diff and evidence at session tier. Escalate critical review (auth,
  migrations, user data deletion) one up. Fable → Opus → Sonnet → Haiku. Cite applicable rules and standards.
  Reuse the writer for fixes. Only parallelize independent changes worth the overhead (≤3 writers,
  separate copies, merge via `git merge-file`). No nested delegation.
- Assign each check once. Share local logs by path with exit status, totals, warnings and distinct failures.
  Repeat required runs and recheck affected changes. Verify full acceptance on the final inputs.
- Done requires warning-free Release, affected suites green, diff checked against rules and a short Russian
  report of changes, checks and gaps.

## Project specifics

- `proto/<service>/.../v1/`: common, backoffice, identity, folio, fit, billing. Package prefix
  `elwark.<service>...v1`, imports relative to proto/. Update protocol v1 in place, independently of
  VERSION (X.Y.Z). No compatibility-only packages.
- No `reserved`. Number fields (including oneof) consecutively from 1 in declaration order, renumber after
  deletion. Enums from 0 (UNSPECIFIED). Use google.protobuf.Timestamp updated_at.
  No revisions, emails, addresses, tokens or raw provider payloads.
- Protobuf account IDs use `elwark.common.v1.AccountId` (`message AccountId { int64 value = 1; }`).
  Use the [shared message](proto/common/v1/types.proto) with positive value, never a bare scalar.
- CI validates VERSION and compiles the schemas with protoc. It does not create tags or releases.
- Owner alone runs submodule commands. Pin contracts/ separately to a release tag, never a branch or
  `update --remote`. Never copy proto files or commit generated code.

```sh
timeout 120 protoc --proto_path=proto --fatal_warnings --include_imports --descriptor_set_out=/dev/null $(find proto -name '*.proto' | sort)
```
