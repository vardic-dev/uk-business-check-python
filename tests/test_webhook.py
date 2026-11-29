import json
import time
import unittest

from uk_business_check import verify_webhook
from tests.helpers import sign

SECRET = "whsec_test_secret"
BODY = json.dumps({"type": "example.event", "data": {"id": "evt_1"}}).encode()


class VerifyWebhookTests(unittest.TestCase):
    def test_accepts_a_correctly_signed_webhook(self):
        self.assertTrue(verify_webhook(BODY, sign(BODY, SECRET), SECRET))

    def test_rejects_a_wrong_secret(self):
        self.assertFalse(verify_webhook(BODY, sign(BODY, "other_secret"), SECRET))

    def test_rejects_a_body_changed_after_signing(self):
        self.assertFalse(verify_webhook(BODY + b" ", sign(BODY, SECRET), SECRET))

    def test_rejects_a_tampered_signature(self):
        header = sign(BODY, SECRET)
        header = header[:-1] + ("0" if header[-1] != "0" else "1")
        self.assertFalse(verify_webhook(BODY, header, SECRET))

    def test_rejects_a_signature_of_the_wrong_length(self):
        self.assertFalse(verify_webhook(BODY, f"t={int(time.time())},v1=abcd", SECRET))

    def test_rejects_an_old_timestamp_unless_tolerance_is_wider(self):
        header = sign(BODY, SECRET, t=int(time.time()) - 3600)
        self.assertFalse(verify_webhook(BODY, header, SECRET))
        self.assertTrue(verify_webhook(BODY, header, SECRET, tolerance_secs=7200))

    def test_rejects_missing_or_malformed_headers(self):
        for header in ["", "garbage", "t=abc,v1=abcd", "v1=abcd", f"t={int(time.time())}"]:
            with self.subTest(header=header):
                self.assertFalse(verify_webhook(BODY, header, SECRET))


if __name__ == "__main__":
    unittest.main()
