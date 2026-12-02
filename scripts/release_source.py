"""Build and validate the reviewed source archive from Git blobs."""

import argparse
from hashlib import sha256
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZIP_STORED, BadZipFile, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parents[1]
NAME = "algorithm-casebook-v0.1.0-source.zip"
SUMS = "SHA256SUMS.txt"
CASES = ("audit_slots", "battery_route", "batch_capacity", "charge_pairs",
         "clean_span", "signal_hops")
SOURCE_FILES = {
    ".gitattributes", ".gitignore", ".github/workflows/ci.yml",
    "README.md", "LICENSE", "CHANGELOG.md", "THIRD_PARTY_NOTICES.md", "catalog.json",
    "casebook/__init__.py", "casebook/__main__.py", "casebook/catalog.py",
    "casebook/practice.py", "casebook/solutions/__init__.py",
    "docs/ARCHITECTURE.md", "docs/ASSESSMENT_RUBRIC.md", "docs/CASEBOOK_INDEX.md",
    "docs/COVER.md", "docs/ENGINEERING_DEFENSE.md", "docs/INSTAGRAM_EN.md",
    "docs/INSTAGRAM_FA.md", "docs/LEARNING_FA.md", "docs/LINKEDIN_DE.md",
    "docs/PORTFOLIO.md", "docs/PRACTICE_PROTOCOL.md", "docs/README.md",
    "docs/SECURITY.md", "docs/SOLUTION_REVIEW.md", "docs/SPEC.md", "docs/TESTING.md",
    "docs/VERIFICATION.md", "docs/WEBSITE_DE.md", "docs/WEBSITE_EN.md", "docs/WEBSITE_FA.md",
    "docs/adr/0001-single-runtime-and-evidence.md", "docs/releases/v0.1.0.md",
    "scripts/release_source.py", "scripts/verify.ps1", "scripts/verify.py",
    "tests/__init__.py", "tests/test_catalog.py", "tests/test_practice.py",
    *(f"cases/{case}.md" for case in CASES),
    *(f"casebook/solutions/{case}.py" for case in CASES),
    *(f"tests/test_{case}.py" for case in CASES),
}


def git(*args):
    result = subprocess.run(
        ["git", "--no-replace-objects", "-c", f"safe.directory={ROOT.as_posix()}", *args],
        cwd=ROOT, capture_output=True, check=False,
    )
    if result.returncode:
        raise ValueError(f"Git {args[0]} failed with exit {result.returncode}")
    return result.stdout


def read_source(commit):
    if not re.fullmatch(r"[a-f0-9]{40}", commit) or (
        git("rev-parse", "--verify", f"{commit}^{{commit}}").decode().strip() != commit
    ):
        raise ValueError("An exact Git commit ID is required")
    tree = {}
    for entry in git("ls-tree", "--full-tree", "-r", "-z", commit).split(b"\0")[:-1]:
        metadata, raw_path = entry.split(b"\t", 1)
        name = raw_path.decode("utf-8")
        mode, kind, oid = metadata.decode("ascii").split()
        if kind != "blob" or mode not in {"100644", "100755"} or name in tree:
            raise ValueError(f"Unexpected tree entry: {name}")
        tree[name] = (int(mode, 8), oid)
    if tree.keys() != SOURCE_FILES:
        difference = sorted(tree.keys() ^ SOURCE_FILES)
        raise ValueError(f"Source inventory mismatch: {', '.join(difference)}")
    return {name: (tree[name][0], git("cat-file", "blob", tree[name][1]))
            for name in sorted(SOURCE_FILES)}


def comment(commit):
    return f"Algorithm Casebook v0.1.0 source {commit}".encode("ascii")


def build(commit, blobs, destination):
    destination.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination) as directory:
        temporary = Path(directory) / NAME
        with ZipFile(temporary, "w", compression=ZIP_STORED) as archive:
            archive.comment = comment(commit)
            for name, (mode, data) in blobs.items():
                member = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                member.create_system = 3
                member.external_attr = mode << 16
                archive.writestr(member, data)
        checksum = Path(directory) / SUMS
        checksum.write_bytes(f"{sha256(temporary.read_bytes()).hexdigest()}  {NAME}\n".encode())
        temporary.replace(destination / NAME)
        checksum.replace(destination / SUMS)


def verify(commit, blobs, destination):
    path = destination / NAME
    digest = sha256(path.read_bytes()).hexdigest()
    if (destination / SUMS).read_bytes() != f"{digest}  {NAME}\n".encode():
        raise ValueError("Checksum manifest does not describe the ZIP")
    with ZipFile(path) as archive:
        if archive.comment != comment(commit) or archive.namelist() != list(blobs):
            raise ValueError("ZIP commit or inventory mismatch")
        for member in archive.infolist():
            mode, data = blobs[member.filename]
            if (member.external_attr >> 16 != mode or member.compress_type != ZIP_STORED
                    or member.date_time != (1980, 1, 1, 0, 0, 0)
                    or archive.read(member) != data):
                raise ValueError(f"ZIP member differs from reviewed source: {member.filename}")
    print(f"{NAME}: {len(blobs)} files, source={commit}, SHA-256={digest}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("build", "verify"))
    parser.add_argument("commit")
    args = parser.parse_args()
    try:
        source = read_source(args.commit)
        folder = ROOT / "bin/release/v0.1.0" / args.commit
        if args.command == "build":
            build(args.commit, source, folder)
        verify(args.commit, source, folder)
    except (OSError, ValueError, BadZipFile) as error:
        parser.exit(2, f"source package: {error}\n")


if __name__ == "__main__":
    main()
