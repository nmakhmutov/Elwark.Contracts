#!/usr/bin/env python3
"""Validate pinned schemas and optionally compile .NET/Rust consumers. No service is started."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def run(args, cwd=ROOT, timeout=300):
    subprocess.run([str(a) for a in args], cwd=cwd, check=True, timeout=timeout)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--buf", default="buf")
    parser.add_argument("--against", help="Git revision of the previous contract source")
    parser.add_argument("--allow-bootstrap", action="store_true")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    expected = json.loads((ROOT / "toolchain.lock.json").read_text())["buf"]
    actual = subprocess.check_output([args.buf, "--version"], text=True, timeout=30).strip()
    if actual != expected:
        raise ValueError(f"Buf {expected} required, found {actual}")

    artifacts = ROOT / ".artifacts"
    artifacts.mkdir(exist_ok=True)
    descriptor = artifacts / "contracts.binpb"
    run([args.buf, "format", "--diff", "--exit-code"])
    run([args.buf, "lint"])
    run([args.buf, "build", "-o", descriptor, "--as-file-descriptor-set"])
    run([sys.executable, "tools/generate_catalog.py", "--buf", args.buf, "--check"])

    if args.against:
        # Verify a real commit first; a typo must not become a successful bootstrap.
        revision = subprocess.check_output(["git", "rev-parse", "--verify", args.against + "^{commit}"],
                                           cwd=ROOT, text=True, timeout=30).strip()
        exists = subprocess.run(["git", "cat-file", "-e", revision + ":buf.yaml"], cwd=ROOT,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
        if exists.returncode:
            if not args.allow_bootstrap or (ROOT / "VERSION").read_text().strip() != "1.0.0":
                raise ValueError("No schema baseline. Initial Notification conversion requires explicit --allow-bootstrap.")
            print("BOOTSTRAP: baseline contains no schemas; first contract release only.", flush=True)
        else:
            with tempfile.TemporaryDirectory(prefix="elwark-proto-baseline-") as directory:
                # git archive extracts trusted tracked schema/config paths from this repository only.
                archive = subprocess.check_output(["git", "archive", revision, "proto", "buf.yaml"], cwd=ROOT, timeout=30)
                import io
                import tarfile
                with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
                    members = tar.getmembers()
                    for member in members:
                        path = Path(member.name)
                        if path.is_absolute() or ".." in path.parts or not (member.isfile() or member.isdir()):
                            raise ValueError("Schema baseline contains a non-regular path.")
                    tar.extractall(directory, members=members)
                baseline = Path(directory) / "baseline.binpb"
                run([args.buf, "build", directory, "-o", baseline, "--as-file-descriptor-set"])
                run([args.buf, "breaking", "--against", baseline])
    else:
        print("No compatibility baseline requested; format/lint/build only.", flush=True)

    if args.smoke:
        net = artifacts / "dotnet-message.bin"
        rust = artifacts / "rust-message.bin"
        project = "tests/smoke/dotnet/Contracts.Smoke.csproj"
        run(["dotnet", "restore", project, "--locked-mode"])
        run(["dotnet", "run", "--no-restore", "--project", project, "--", "write", net])
        run(["cargo", "run", "--locked", "--manifest-path", "tests/smoke/rust/Cargo.toml", "--", net, rust], timeout=600)
        run(["dotnet", "run", "--no-build", "--project", project, "--", "verify", rust])
    print("Contract checks passed.", flush=True)


if __name__ == "__main__":
    try:
        main()
    except (subprocess.SubprocessError, ValueError, OSError) as error:
        print(f"Contract check failed: {error}", file=sys.stderr)
        sys.exit(1)
