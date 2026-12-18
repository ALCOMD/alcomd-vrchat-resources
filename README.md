# ALCOMD VRChat Resources

ALCOMD VRChat Resources supplies the VRChat Official and Curated VPM repositories and Avatar and Worlds project templates for Unity 2019, 2022, and 6. ALCOMD Core manages these resources while the extension is enabled. The package contains only resources and runs no program.

## Install

Open the [VRChat Resources extension listing](https://alcomd.github.io/alcomd-vrchat-resources/) and select **Install in ALCOMD**, or manually add the [extension source](https://alcomd.github.io/alcomd-vrchat-resources/com.vrclearn.alcomd-vrchat-resources/index.json) in ALCOMD. Enable the extension after installation. Download the `.alcomdextension` archive from the [releases page](https://github.com/ALCOMD/alcomd-vrchat-resources/releases) for local installation.

## Build

Use Python 3.11 or later.

```console
python -B -m unittest discover -s tests -v
python tools/build.py
```

The build writes `dist/alcomd-vrchat-resources.alcomdextension`. The archive contains the root `package.json` manifest, the `resources/catalog.json` catalog, and six portable template archives. [Template inputs and licensing](templates/scaffolds/README.md)

Install the package through ALCOMD and enable it to add the repositories and templates. The build tools use AGPL-3.0-only. The Unity scaffold license accompanies every template.

## Releases

The [release workflow](.github/workflows/release-extension.yml) validates the assembled package against [its manifest](extension/package.json) and publishes the matching [changelog](CHANGELOG.md) section. See the [extension guides](https://github.com/ALCOMD/Extension-Template-Docs).
