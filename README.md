# ALCOMD VRChat Resources

ALCOMD VRChat Resources supplies the VRChat Official and Curated VPM repositories and Avatar and Worlds project templates for Unity 2019, 2022, and 6. ALCOMD Core manages these resources while the extension is enabled. The guest provides the base extension lifecycle and requests no permissions.

## Build

Use Python 3.11 or later and the Rust toolchain in `rust-toolchain.toml`. Build with the fingerprint that matches the Ed25519 key the package signer will use.

```console
python tools/build.py --publisher-fingerprint ed25519-sha256:<public-key-sha256>
```

The build writes the content tree to `dist/content/` and prints the canonical package digest. The output contains the compiled WASM component, the signed-content manifest and catalog, and six portable template archives. [Template inputs and licensing](templates/scaffolds/README.md)

Provide the printed digest to your approved signer. Use the ALCOMD package-signing v1 format to produce the public signature envelope. The packager uses Node.js to verify the detached Ed25519 signature before assembling the archive.

```console
python tools/package.py dist/content path/to/alcomd-signature-v1.json dist/alcomd-vrchat-resources.alcomdextension
```

Install the package through ALCOMD and enable it to add the repositories and templates. The guest and build tools use AGPL-3.0-only. The Unity scaffold license accompanies every template.
