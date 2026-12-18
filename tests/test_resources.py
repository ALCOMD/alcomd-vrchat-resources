import hashlib
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from tools import build, check_release


class ResourceTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.release = self.root / "assets"
        build.build_release(self.release)
        self.tag = "v" + json.loads((build.ROOT / build.MANIFEST).read_bytes())["version"]
        self.archive = next(self.release.glob("*.alcomdextension"))

    def test_reproducible_package_and_verified_templates(self):
        check_release.verify_assets(self.tag, self.release)
        second = self.root / "rebuild.alcomdextension"
        build.build(second)
        self.assertEqual(second.read_bytes(), self.archive.read_bytes())
        with ZipFile(self.archive) as package:
            self.assertEqual(len(package.namelist()), 8)
            self.assertNotIn("backend", json.loads(package.read(build.MANIFEST)))
            catalog = json.loads(package.read("resources/catalog.json"))
            self.assertEqual({repo["key"]: repo["url"] for repo in catalog["repositories"]}, {
                "official": "https://vrchat.github.io/packages/index.json",
                "curated": "https://vrchat-community.github.io/vpm-listing-curated/index.json",
            })
            self.assertEqual(len(catalog["templates"]), 6)
            for item in catalog["templates"]:
                self.assertEqual(item["archive"], f"resources/templates/{item['key']}.alcomdtemplate")
                with ZipFile(BytesIO(package.read(item["archive"]))) as template:
                    self.assertIn("LICENSE", template.namelist())
                    self.assertIn(build.VPM_MANIFEST, template.namelist())
                    self.assertIsNone(template.testzip())

    def test_rejects_unlisted_payload_even_with_recomputed_checksums(self):
        with ZipFile(self.archive, "a") as package:
            package.writestr("bin/windows-x86_64/program.exe", b"invalid")
        checksums = self.release / check_release.CHECKSUMS
        checksums.write_text("".join(
            f"{hashlib.sha256(item.read_bytes()).hexdigest()}  {item.name}\n"
            for item in self.release.iterdir() if item != checksums
        ), encoding="ascii")
        with self.assertRaisesRegex(ValueError, "resource inputs"):
            check_release.verify_assets(self.tag, self.release)


if __name__ == "__main__":
    unittest.main()
