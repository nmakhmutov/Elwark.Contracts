# Elwark.Contracts

Shared internal gRPC schemas for Elwark services. Consumers generate code from
the pinned schemas in their own repositories; do not copy proto files or commit
generated code.

## Public API tokens

Access tokens for a product's public HTTP API are issued by Identity and carry these agreed names.

| Client | Audience | Scope | Used for |
| --- | --- | --- | --- |
| `elwark.folio.desktop` | `folio-api` | `folio.device` | Device registration in Folio, `POST /client/v1/devices` |

Folio must check both the audience and the scope. Tokens are signed with ES384.

## Release a version

`VERSION` contains a numeric `X.Y.Z` without a `v` prefix or leading zeroes.
Release versions are independent of the wire package version `.v1`.

1. Review schema changes and producer and consumer behavior. Complete the outstanding first-release
   decisions and Billing review in the release plan.
2. Change `VERSION` to the intended new version and merge the reviewed commit
   into `master`. Once schema checks pass, CI publishes an annotated `vX.Y.Z`
   tag at that exact commit and creates a GitHub Release. Tags are immutable;
   a tag pointing to another commit fails the job. A rerun can complete a missing
   release for a tag already pointing to the same commit.
3. Check the release and CI run, then update each consumer pin in a separate PR.

Installing the workflow alone does not publish the current `1.0.0`; the first
automatic release requires a subsequent change to `VERSION` on `master`.
PRs, `main`, and manual runs perform checks only. Only the publish job receives
`contents: write`. Events created by `GITHUB_TOKEN` do not start downstream
workflows; future cross-repository updates require separate integration and
credentials. Contracts has no runtime to deploy. Changes to `.v1` may be
incompatible and require coordination. CI runs `buf format` and `buf build` only.

## Release rules

A release tag never moves and is never reused. Every consumer pin update is a
separate PR; it runs the consumer's compile, unknown enum/oneof, deadline/error
and product tests. Schema PRs carry the schema diff.

## Add Contracts to a consumer

Start from a reviewed, committed integration (code generation, CI and build
configuration). Preserve unrelated work separately; the working tree and index
must be clean. Commit all needed reviewed source and configuration changes first
and rerun checks. Do not commit generated code. Use the existing PR branch workflow.

For Identity, the owner runs these commands after the tag has been published:

```sh
cd /Users/neil/git/Elwark.Identity
timeout 120 git submodule add git@github.com:nmakhmutov/Elwark.Contracts.git contracts
timeout 120 git -C contracts switch --detach v1.0.0
```

Replace `v1.0.0` with the published version. Verify the committed configuration generates
the required client and server code from `contracts/proto`. With Docker running
for integration tests, build and test before committing:

```sh
timeout 600 dotnet build Elwark.Identity.slnx
timeout 900 dotnet test Elwark.Identity.slnx
```

After checks pass, the owner pushes the pin from the consumer PR branch:

```sh
timeout 120 git add .gitmodules contracts
timeout 120 git commit -m "Pin Contracts v1.0.0"
timeout 120 git push
```

Open a PR, wait for CI and merge through the normal workflow. `.gitmodules`
stores the URL; the parent gitlink records the exact commit. A detached HEAD in
`contracts/` is expected; do not track a branch.

For a new checkout of a consumer, initialize its submodules when cloning:

```sh
timeout 120 git clone --recurse-submodules git@github.com:nmakhmutov/Elwark.Identity.git
```

For an existing checkout, run from its root:

```sh
timeout 120 git submodule sync --recursive
timeout 120 git submodule update --init --recursive
```

These commands restore the committed pin. Do not use `--remote` in builds or
checkout workflows.

## Update a consumer

After publication, start from the committed integration and clean tree and index
described above. On the existing consumer PR branch, run from its root:

```sh
timeout 120 git -C contracts fetch --tags origin
timeout 120 git -C contracts switch --detach vX.Y.Z
```

Replace `vX.Y.Z` with the new published tag. Update generated-code inputs and
consumer behavior as needed, then build and run the consumer's tests. If this update requires source or configuration changes, stage those reviewed
files explicitly alongside `contracts` before committing. After checks pass, the
owner commits and pushes the pin on that PR branch:

```sh
timeout 120 git add contracts
timeout 120 git commit -m "Update Contracts to vX.Y.Z"
timeout 120 git push
```

Open the separate PR, wait for CI and merge through the normal workflow.
Deployment is a separate step.

## Build and deploy consumers

Contracts has no runtime to deploy. CI and deployment builds must check out the
consumer repository with submodules recursively and have read access to the
private Contracts repository. For Identity's GitHub Actions workflow, configure
`secrets.CONTRACTS_READ_TOKEN` for the recursive checkout. That token must have
Contents: read access to both private repositories, Identity and Contracts; a
fine-grained token must include both selected repositories. Do not put
credentials in the repository.

Use the consumer repository root as the build context so it includes the pinned
`contracts/` directory. Build and test the consumer against that pin, then
deploy its own artifacts using the consumer's deployment process. For in-place
v1 changes, coordinate producer and consumer behavior and deployment order;
check the relevant services together before rollout.
