#!/usr/bin/env python3
"""Report remote schema releases for a pinned consumer submodule without changing its checkout."""
import argparse
from pathlib import Path
import re
import subprocess
import sys


def latest_release(refs):
    versions = {}
    for line in refs.splitlines():
        parts = line.split()
        if len(parts) != 2 or not re.fullmatch(r"[0-9a-f]{40,64}", parts[0]):
            continue
        match = re.fullmatch(r"refs/tags/v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(\^\{\})?", parts[1])
        if match:
            version = tuple(int(match.group(i)) for i in range(1, 4))
            current = versions.get(version)
            if current is None or match.group(4):
                versions[version] = (parts[0], bool(match.group(4)))
    if not versions:
        raise ValueError("No stable contract release tags exist yet.")

    version = max(versions)

    return version, versions[version][0]


def git(path, *args):
    return subprocess.check_output(["git", "-C", str(path), *args], text=True, timeout=30).strip()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--consumer-root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    root = args.consumer_root.resolve()
    submodule = root / "contracts"
    tree = git(root, "ls-tree", "HEAD", "contracts").split()
    if len(tree) < 3 or tree[0] != "160000":
        raise ValueError("Consumer HEAD must contain the reviewed contracts/ gitlink first.")
    pinned = tree[2]
    if git(submodule, "rev-parse", "HEAD") != pinned:
        raise ValueError("contracts/ checkout differs from the pinned consumer commit.")
    version, commit = latest_release(git(submodule, "ls-remote", "--tags", "origin"))
    release = "v" + ".".join(str(v) for v in version)
    if pinned == commit:
        print(f"Contracts are up to date: {release} ({pinned}).")
        return 0

    # An untagged/newer reviewed pin is never automatically replaced or downgraded.
    local = git(submodule, "tag", "--points-at", pinned)
    try:
        local_version, _ = latest_release("\n".join(pinned + " refs/tags/" + tag for tag in local.splitlines()))
    except ValueError:
        local_version = None
    if local_version is not None and local_version >= version:
        if local_version == version:
            raise ValueError("Release tag points to a different commit; investigate a moved tag.")
        print(f"Pinned release is newer than remote {release}; no downgrade requested.")
        return 0

    print(f"Contract update available: {release} ({commit}); pinned {pinned}. Review changelog and open a gitlink update PR.")

    return 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (subprocess.SubprocessError, ValueError, OSError) as error:
        print(f"Contract update check failed: {error}", file=sys.stderr)
        sys.exit(1)
