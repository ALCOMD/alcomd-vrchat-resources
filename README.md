# ALCOMD VRChat Resources

ALCOMD VRChat Resources supplies the VRChat Official and Curated VPM repositories and Avatar and Worlds project templates for Unity 2019, 2022, and 6. ALCOMD Core manages these resources while the extension is enabled. The guest provides the base extension lifecycle and requests no permissions.

## Install

Add the [VRChat Resources extension source](https://github.com/ALCOMD/alcomd-vrchat-resources/releases/latest/download/index.json) to ALCOMD, then install and enable the extension. The [releases page](https://github.com/ALCOMD/alcomd-vrchat-resources/releases) also offers the `.alcomdextension` archive for local installation.

## Build

Use Python 3.11 or later and the Rust toolchain in `rust-toolchain.toml`.

```console
python tools/build.py
```

The build writes `dist/alcomd-vrchat-resources.alcomdextension`. The archive contains the root `package.json` manifest, the compiled WASM component, the resource catalog, and six portable template archives. [Template inputs and licensing](templates/scaffolds/README.md)

Install the package through ALCOMD and enable it to add the repositories and templates. The guest and build tools use AGPL-3.0-only. The Unity scaffold license accompanies every template.
