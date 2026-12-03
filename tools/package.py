"""Verify an external signature envelope and assemble the extension ZIP."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile
import tomllib

from build import MANIFEST, content_digest, content_files, write_archive


ENVELOPE = "META-INF/alcomd-signature-v1.json"
SIGNATURE_FIELDS = {
    "formatVersion", "algorithm", "packageDigest", "publicKey", "publisherFingerprint", "signature",
}
VERIFY = r"""
const { createPublicKey, verify } = require("node:crypto");
const [publicKey, digest, signature] = process.argv.slice(1);
const publicKeyDer = Buffer.concat([
    Buffer.from("302a300506032b6570032100", "hex"),
    Buffer.from(publicKey, "hex"),
]);
const key = createPublicKey({ key: publicKeyDer, type: "spki", format: "der" });
const message = Buffer.concat([
    Buffer.from("ALCOMD-EXT-SIGNATURE-V1\0"),
    Buffer.from(digest, "hex"),
]);
if (!verify(null, message, key, Buffer.from(signature, "hex"))) {
    process.exitCode = 1;
}
"""


def validate_envelope(files: dict[str, bytes], signature: dict) -> None:
    if not isinstance(signature, dict) or set(signature) != SIGNATURE_FIELDS:
        raise ValueError("Unexpected extension signature envelope fields")
    version = signature["formatVersion"]
    if type(version) is not int or version != 1 or signature["algorithm"] != "ed25519":
        raise ValueError("Unsupported extension signature format")
    for field, size in (("publicKey", 64), ("packageDigest", 64), ("signature", 128)):
        if not isinstance(signature[field], str) or not re.fullmatch(rf"[0-9a-f]{{{size}}}", signature[field]):
            raise ValueError(f"Invalid signature envelope {field}")

    manifest = tomllib.loads(files[MANIFEST].decode("utf-8"))
    fingerprint = "ed25519-sha256:" + hashlib.sha256(bytes.fromhex(signature["publicKey"])).hexdigest()
    if fingerprint != manifest["publisher_key_fingerprint"] or fingerprint != signature["publisherFingerprint"]:
        raise ValueError("The signing key does not match the publisher fingerprint")
    digest = content_digest(files)
    if signature["packageDigest"] != digest:
        raise ValueError("The signature does not cover the supplied extension content")
    subprocess.run(
        ["node", "-e", VERIFY, signature["publicKey"], digest, signature["signature"]],
        check=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("content", type=Path)
    parser.add_argument("envelope", type=Path)
    parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    output = arguments.output.resolve()
    content = arguments.content.resolve()
    if output.suffix != ".alcomdextension" or output.exists() or output.is_relative_to(content):
        parser.error("Output must be a new .alcomdextension file outside the content directory")

    if not content.is_dir() or (content / ENVELOPE).exists():
        parser.error("Expected an unsigned content directory from tools/build.py")
    envelope = arguments.envelope.read_bytes()
    files = content_files(content)
    validate_envelope(files, json.loads(envelope))
    files[ENVELOPE] = envelope
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent, prefix=".alcomd-vrchat-") as work:
        pending = Path(work) / output.name
        write_archive(pending, files)
        pending.rename(output)


if __name__ == "__main__":
    main()
