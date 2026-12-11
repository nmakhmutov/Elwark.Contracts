# Elwark Contracts

The single source of the internal gRPC contracts of Elwark (Identity, Folio, Fit, Billing): `.proto` schemas, their
semantic changelog and releases. Consumers pin this repository as a `contracts/` submodule and generate code at build
time in their own repositories; nothing here runs or deploys.

## Working rules

This section is identical in every Elwark repository.

- **Code style in every language:** no comments of any kind in code you write or change (`//`, `/* */`, `///`,
  `@* *@`, `<!-- -->`, CSS/JS comments); keep comments you did not write. A `return` on its own line after other
  statements gets one blank line above it, except as the first statement of a block, the body of a brace-less
  `if`/`else`/loop, a `case` statement or a one-line guard.
- **Owner:** the owner's newest instruction wins. Unclear or conflicting requirement: ask, never guess. Reply to the
  owner only in Russian, one question at a time; identifiers, paths and commands stay as they are.
- **Git:** without a direct instruction from the owner never create branches or worktrees, commit, push, stash or
  change the index. Restore a file with `git show HEAD:path > path`. Never create a nested repository.
- **Commands:** run every command plainly with `timeout <seconds>` (`timeout 900 dotnet test <solution>`), without
  environment prefixes or redirected home folders. No `sed -i`; no backup or stray files. If a tool cannot write where
  it needs, stop and ask.
- **Secrets** never go into sources, docs, images or logs.
- **Delegation:** the session model orchestrates and does not write code. Implementation goes to the model one tier
  below the orchestrator, review to the orchestrator's tier, a critical review (authentication, migrations, deleting
  user data) one tier above. Tiers: Fable → Opus → Sonnet → Haiku. At most three code-writing agents at once, each in
  its own copy; results merge with `git merge-file`. Every brief repeats this section and the engineering standard.
- **Done** means: Release build with zero warnings, all affected test suites green, the diff checked against these
  rules, and a short Russian report of what changed, what was run and what is not done.

## Project specifics

| Path | Contents |
|---|---|
| `proto/elwark/<service>/.../v1/` | Schemas: `common/v1`, `identity/{accounts,admin,events,messaging,security}/v1`, `folio/admin/v1`, `fit/admin/v1`, `billing/{v1,admin/v1,events/v1}` |
| `buf.yaml` | Module `proto`, lint `STANDARD`, breaking `FILE` |
| `VERSION`, `CHANGELOG.md` | Release version `X.Y.Z`; semantic notes per release |
| `.github/workflows/contracts.yml` | `buf format`, `buf lint`, `buf build` with Buf 1.75.0; publishes the tag |
| `docs/CRYPTO-PROFILE.md` | Crypto profile of all services |

```sh
timeout 120 buf format --diff --exit-code
timeout 120 buf lint
timeout 120 buf build
```

- **Packages** match directories (`elwark.identity.accounts.v1`); `.v1` is the protocol major, independent of the
  release version. Changes update the current `.v1` in place; no compatibility-only packages. `buf breaking` is not a
  gate under the owner's v1 policy and is re-enabled only by an owner decision.
- **Numbering:** never `reserved`; message fields are numbered consecutively from 1 in declaration order (`oneof`
  fields included) and renumbered after a deletion; enum values from 0, starting with `UNSPECIFIED`.
- **Content:** `AccountId` is a decimal string (`elwark.common.v1.AccountId`), never a number. Freshness is
  `google.protobuf.Timestamp updated_at`; there are no revision counters. No emails, addresses, tokens or raw provider
  payloads in schemas. Format with `buf format`.
- **Change flow:** schema diff and its `CHANGELOG.md` entry (limits, permission mapping, deadlines, errors) in one
  change → owner review → the owner merges a `VERSION` change to `master` → CI creates the annotated tag `vX.Y.Z` and a
  GitHub Release. Tags are never moved or reused; agents never tag or push.
- **Consumers** pin `contracts/` to a release tag in a separate change, never build against a branch or
  `update --remote`, never copy proto files and never commit generated code. The owner runs submodule commands.
- **Crypto profile** for every service: [docs/CRYPTO-PROFILE.md](docs/CRYPTO-PROFILE.md) (ES384, AES-256, TLS 1.3,
  OpenSSL 3.5 or newer). Queue:
  [ROADMAP.md](../Elwark.Folio/docs/tasks/ROADMAP.md).
