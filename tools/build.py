"""Build the VRChat Resources extension archive."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import zipfile


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "templates" / "scaffolds"
PACKAGE_NAME = "alcomd-vrchat-resources"
MANIFEST = "package.json"
CATALOG = "component/resources.json"
VPM_MANIFEST = "Packages/vpm-manifest.json"
PLAYER_SETTINGS = "ProjectSettings/ProjectSettings.asset"
VERSIONS = {
    "6000": "6000.0.67f1",
    "2022": "2022.3.22f1",
    "2019": "2019.4.31f1",
}
SOURCE_ARCHIVES = {
    "unity6-projects.zip": "7395033e128b692b55cdfca469ca45f2ffdc3c1f290f5e9831042ee35b8cc14e",
    "unity-2019-2022-projects.zip": "744f395c10e33383c7fb532fac0ca05ebda84a40c3d97e9a3634926838869bbc",
}


def check_sources() -> None:
    for name, expected in SOURCE_ARCHIVES.items():
        actual = hashlib.sha256((SOURCE / name).read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError(f"Unexpected SHA-256 for {name}: {actual}")


def template_inputs(key: str) -> dict[str, bytes]:
    family, year = key.rsplit("-", maxsplit=1)
    if family not in ("avatars", "worlds") or year not in VERSIONS:
        raise ValueError(f"Unknown template key: {key}")
    unity_version = VERSIONS[year]
    source_name = "unity6-projects.zip" if year == "6000" else "unity-2019-2022-projects.zip"
    prefix = f"{family}-{unity_version}/"
    with zipfile.ZipFile(SOURCE / source_name) as source:
        files = {
            item.filename.removeprefix(prefix): source.read(item)
            for item in source.infolist()
            if item.filename.startswith(prefix) and not item.is_dir()
        }

    settings, matches = re.subn(
        rb"(?m)^  productName:[^\r\n]*",
        b"  productName: AlcomdTemplate",
        files[PLAYER_SETTINGS],
    )
    if matches != 1:
        raise ValueError(f"Expected one Unity productName for {key}")
    files[PLAYER_SETTINGS] = settings

    if year == "2019":
        direct = json.loads(files[VPM_MANIFEST])["dependencies"]
        package_manifest = {
            "dependencies": {key: {"version": value["version"]} for key, value in direct.items()},
            "locked": {
                "com.vrchat.base": {"version": "3.4.2"},
                f"com.vrchat.{family}": {"version": "3.4.2"},
            },
        }
        files[VPM_MANIFEST] = json.dumps(package_manifest, sort_keys=True, separators=(",", ":")).encode("utf-8")

    files["LICENSE"] = (SOURCE / "LICENSE").read_bytes()
    name = f"VRChat {family.capitalize()}"
    name = f"{name} · {unity_version}" if year == "6000" else f"{name} {year}"
    files["package.json"] = json.dumps(
        {
            "name": f"com.vrclearn.alcomd.templates.vrchat.{family}.{year}",
            "displayName": name,
        },
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode("utf-8")
    return files


def write_archive(path: Path, files: dict[str, bytes]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, mode="x", allowZip64=False) as archive:
        for name, data in sorted(files.items()):
            entry = zipfile.ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data)


def build_guest(staging: Path) -> None:
    target = ROOT / "target"
    subprocess.run(
        [
            "cargo",
            "build",
            "--locked",
            "--release",
            "-p",
            "alcomd-vrchat-guest",
            "--target",
            "wasm32-unknown-unknown",
            "--target-dir",
            str(target),
        ],
        cwd=ROOT,
        check=True,
    )
    core_wasm = target / "wasm32-unknown-unknown/release/alcomd_vrchat_guest.wasm"
    subprocess.run(
        [
            "cargo",
            "run",
            "--locked",
            "--release",
            "-p",
            "alcomd-vrchat-component",
            "--target-dir",
            str(target),
            "--",
            str(core_wasm),
            str(staging / "component/extension.wasm"),
        ],
        cwd=ROOT,
        check=True,
    )


def content_files(staging: Path) -> dict[str, bytes]:
    return {
        entry.relative_to(staging).as_posix(): entry.read_bytes()
        for entry in staging.rglob("*")
        if entry.is_file()
    }


def build(output: Path) -> None:
    if output.exists():
        raise FileExistsError(f"Output already exists: {output}")
    check_sources()
    manifest = (ROOT / MANIFEST).read_text(encoding="utf-8")
    resources = json.loads((ROOT / CATALOG).read_bytes())

    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent, prefix=".alcomd-vrchat-") as temporary:
        staging = Path(temporary) / "content"
        (staging / MANIFEST).parent.mkdir()
        (staging / MANIFEST).write_bytes(manifest.encode("utf-8"))
        (staging / CATALOG).parent.mkdir()
        shutil.copyfile(ROOT / CATALOG, staging / CATALOG)
        for template in resources["templates"]:
            path = f"component/templates/{template['key']}.alcomdtemplate"
            if template["archive"] != path:
                raise ValueError(f"Unexpected archive path for {template['key']}")
            files = template_inputs(template["key"])
            write_archive(staging / path, files)
        build_guest(staging)
        archive = Path(temporary) / output.name
        write_archive(archive, content_files(staging))
        archive.rename(output)


def build_release(output: Path) -> None:
    version = json.loads((ROOT / MANIFEST).read_bytes())["version"]
    if not isinstance(version, str) or not re.fullmatch(r"[0-9][0-9A-Za-z.+-]*", version):
        raise ValueError("Expected a package version suitable for a release filename")
    stem = f"{PACKAGE_NAME}-{version}"
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent, prefix=".vrchat-release-") as temporary:
        release = Path(temporary) / "release"
        release.mkdir()
        archive = release / f"{stem}.alcomdextension"
        build(archive)
        manifest = release / f"{stem}.package.json"
        with zipfile.ZipFile(archive) as package:
            manifest.write_bytes(package.read(MANIFEST))
        digests = "".join(
            f"{hashlib.sha256(asset.read_bytes()).hexdigest()}  {asset.name}\n"
            for asset in (archive, manifest)
        )
        (release / "SHA256SUMS.txt").write_bytes(digests.encode("ascii"))
        release.rename(output)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--output", type=Path, help="write a new .alcomdextension archive")
    mode.add_argument("--release-dir", type=Path, help="write the three release assets to a new directory")
    arguments = parser.parse_args()
    if arguments.release_dir is not None:
        output = arguments.release_dir.absolute()
        if output.exists() or output.is_symlink():
            parser.error("--release-dir must be a new directory")
        build_release(output)
    else:
        output = arguments.output or ROOT / f"dist/{PACKAGE_NAME}.alcomdextension"
        output = output.absolute()
        if output.suffix != ".alcomdextension" or output.exists() or output.is_symlink():
            parser.error("--output must be a new .alcomdextension file")
        build(output)
    print(output)


if __name__ == "__main__":
    main()
