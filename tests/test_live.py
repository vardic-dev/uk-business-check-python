"""Optional smoke test against the public sandbox.

Skipped unless VARDIC_TEST_KEY is set to a vd_test_ key (free at https://vardic.dev/signup).
Sandbox calls are never counted.
"""
import os
import unittest

from uk_business_check import BusinessCheck, VardicApiError

KEY = os.environ.get("VARDIC_TEST_KEY")


@unittest.skipUnless(KEY, "set VARDIC_TEST_KEY to a vd_test_ key to run")
class SandboxSmokeTests(unittest.TestCase):
    def api(self):
        return BusinessCheck(api_key=KEY, base_url=os.environ.get("VARDIC_BASE_URL", "https://api.vardic.dev"))

    def test_check_returns_a_company(self):
        self.assertTrue(self.api().check("00445790")["data"]["company"]["name"])

    def test_unknown_company(self):
        with self.assertRaises(VardicApiError) as cm:
            self.api().check("00000000")
        self.assertEqual(cm.exception.code, "company_not_found")


if __name__ == "__main__":
    unittest.main()
