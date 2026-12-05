# ALCOMD VRChat Resources

ALCOMD VRChat Resources supplies the VRChat Official and Curated VPM repositories and Avatar and Worlds project templates for Unity 2019, 2022, and 6. ALCOMD Core manages these resources while the extension is enabled. The guest provides the base extension lifecycle and requests no permissions.

## Install

Open the [VRChat Resources extension listing](https://alcomd.github.io/alcomd-vrchat-resources/) and select **Install in ALCOMD**, or manually add the [extension source](https://alcomd.github.io/alcomd-vrchat-resources/sources/com.vrclearn.alcomd-vrchat-resources.json) in ALCOMD. Enable the extension after installation. Download the `.alcomdextension` archive from the [releases page](https://github.com/ALCOMD/alcomd-vrchat-resources/releases) for local installation.

## Build

Use Python 3.11 or later and the Rust toolchain in `rust-toolchain.toml`.

```console
python tools/build.py
```

The build writes `dist/alcomd-vrchat-resources.alcomdextension`. The archive contains the root `package.json` manifest, the compiled WASM component, the resource catalog, and six portable template archives. [Template inputs and licensing](templates/scaffolds/README.md)

Install the package through ALCOMD and enable it to add the repositories and templates. The guest and build tools use AGPL-3.0-only. The Unity scaffold license accompanies every template.

## Publish

Build the release assets from the version in `package.json`.

```console
python tools/build.py --release-dir dist/release
```

Upload all three files from `dist/release/` to the GitHub Release whose tag matches `v<version>`. The directory contains the `.alcomdextension` archive, its standalone package manifest, and `SHA256SUMS.txt`.

The **Build extension listing** workflow uses the [ALCOMD extension listing template](https://github.com/ALCOMD/Template-Extension-Listing) and this repository's `listing.toml` to publish the listing to GitHub Pages. Run it from the default branch if publishing the release did not trigger a deployment. See the [changelog](CHANGELOG.md) for release notes.
