import unittest

import build_release


class ReleaseTest(unittest.TestCase):
    def test_only_expected_version_and_package_are_accepted(self):
        info = "package: name='com.nagraksha.firstaid' versionCode='3' versionName='1.0.0-preview.3'"
        self.assertEqual(build_release.apk_version(info, None), ("1.0.0-preview.3", 3))
        with self.assertRaises(ValueError):
            build_release.apk_version(info, "1.0.0")
        with self.assertRaises(ValueError):
            build_release.apk_version(info.replace("firstaid", "other"), None)

    def test_wrong_signer_rejected(self):
        line = "Signer #1 certificate SHA-256 digest: "
        build_release.verify_signer(line + "a" * 64, "a" * 64)
        with self.assertRaises(ValueError):
            build_release.verify_signer(line + "b" * 64, "a" * 64)
        with self.assertRaises(ValueError):
            build_release.verify_signer("", "a" * 64)
