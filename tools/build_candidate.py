"""Build and hash Windows RC artifacts with pinned offline build dependencies."""

import argparse
import gzip
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
import time
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]


def source_archive(raw, destination, epoch):
    with tarfile.open(raw, "r:gz") as source, destination.open("xb") as output:
        with gzip.GzipFile(filename="", fileobj=output, mode="wb", mtime=epoch) as compressed:
            with tarfile.open(mode="w", fileobj=compressed, format=tarfile.PAX_FORMAT) as target:
                for entry in sorted(source.getmembers(), key=lambda entry: entry.name):
                    if not (entry.isfile() or entry.isdir()):
                        raise ValueError(f"Unexpected source archive member {entry.name}")
                    entry.mtime = epoch
                    entry.uid = entry.gid = 0
                    entry.uname = entry.gname = ""
                    entry.pax_headers = {}
                    entry.mode = 0o755 if entry.isdir() else 0o644
                    target.addfile(entry, source.extractfile(entry) if entry.isfile() else None)


def skills_archive(destination, epoch):
    files = sorted(ROOT.glob(".agents/skills/*/SKILL.md"))
    if len(files) != 24:
        raise ValueError("Expected exactly 24 skill manifests")
    files.append(ROOT / "LICENSE")
    entries = {path.relative_to(ROOT).as_posix(): path.read_bytes() for path in files}
    entries["ZELIO-SKILLS-INSTALL.md"] = (
        "# Install the Zelio Agent Skills\n\n"
        "Extract the .agents/skills directory into a Windows Codex workspace. "
        "Open Codex from that workspace and invoke a skill by its manifest name. "
        "Use the matching Zelio source archive for example projects and referenced guides.\n"
    ).encode("utf-8")
    with ZipFile(destination, "x") as output:
        for name, content in sorted(entries.items()):
            entry = ZipInfo(name, time.gmtime(epoch)[:6])
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            output.writestr(entry, content, compress_type=ZIP_DEFLATED, compresslevel=9)


def build(output, epoch):
    if not 315532800 <= epoch <= 4294967295:
        raise ValueError("Expected a ZIP and gzip compatible Unix timestamp")
    output.mkdir(parents=True, exist_ok=False)
    env = os.environ | {"SOURCE_DATE_EPOCH": str(epoch)}
    subprocess.run([sys.executable, "-m", "pip", "wheel", "--no-index", "--no-deps",
                    "--no-build-isolation", "--no-cache-dir", "-w", str(output), "."],
                   cwd=ROOT, env=env, check=True)
    with TemporaryDirectory(prefix="zelio-sdist-") as staging:
        subprocess.run([sys.executable, "-c", "from setuptools.build_meta import build_sdist; "
                        "import sys; build_sdist(sys.argv[1])", staging], cwd=ROOT, env=env, check=True)
        raw, = Path(staging).glob("*.tar.gz")
        source_archive(raw, output / raw.name, epoch)
    wheel, = output.glob("*.whl")
    version = wheel.name.split("-")[1]
    skills_archive(output / f"zelio-agent-skills-{version}.zip", epoch)
    with (output / "SHA256SUMS.txt").open("x", encoding="ascii", newline="\n") as manifest:
        for path in sorted(output.iterdir()):
            if path.name != "SHA256SUMS.txt":
                manifest.write(f"{sha256(path.read_bytes()).hexdigest()}  {path.name}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--epoch", type=int, required=True)
    args = parser.parse_args()
    build(args.output.resolve(), args.epoch)
