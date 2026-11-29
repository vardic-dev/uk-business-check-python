import json
import os
import unittest
from unittest import mock
from urllib.parse import parse_qs, urlsplit

from uk_business_check import BusinessCheck, VardicApiError
from tests.helpers import http_error, ok, patch_urlopen


def make(**kw):
    return BusinessCheck(api_key="vd_test_abc", **kw)


class ConstructorTests(unittest.TestCase):
    def test_requires_a_key(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ValueError) as cm:
                BusinessCheck()
        self.assertIn("VARDIC_API_KEY", str(cm.exception))

    def test_reads_key_from_environment(self):
        with mock.patch.dict(os.environ, {"VARDIC_API_KEY": "vd_test_env"}):
            self.assertEqual(BusinessCheck().api_key, "vd_test_env")

    def test_base_url_default_and_trailing_slash(self):
        self.assertEqual(make().base_url, "https://api.vardic.dev")
        self.assertEqual(make(base_url="https://example.test/").base_url, "https://example.test")


class RequestTests(unittest.TestCase):
    def call(self, fn, payload=None):
        patcher, fake = patch_urlopen(ok(payload if payload is not None else {}))
        with patcher:
            result = fn(make())
        return result, fake.requests[0], fake

    def test_check_plain(self):
        result, req, fake = self.call(lambda a: a.check("00445790"), {"data": {"risk": "low"}})
        self.assertEqual(result, {"data": {"risk": "low"}})
        self.assertEqual(req.get_method(), "GET")
        self.assertEqual(req.full_url, "https://api.vardic.dev/v1/companies/00445790")
        self.assertEqual(req.get_header("X-api-key"), "vd_test_abc")
        self.assertTrue(req.get_header("User-agent").startswith("vardic-python/"))
        self.assertIsNone(req.data)
        self.assertEqual(fake.timeouts[0], 15.0)

    def test_check_query_options(self):
        _, req, _ = self.call(lambda a: a.check("00445790", vat="GB123456789", eori="GB123456789000",
                                                include=["charity", "filings"]))
        u = urlsplit(req.full_url)
        self.assertEqual(u.path, "/v1/companies/00445790")
        q = parse_qs(u.query)
        self.assertEqual(q, {"vat": ["GB123456789"], "eori": ["GB123456789000"], "include": ["charity,filings"]})

    def test_check_encodes_company_number(self):
        _, req, _ = self.call(lambda a: a.check("SC 123/4"))
        self.assertEqual(req.full_url, "https://api.vardic.dev/v1/companies/SC%20123%2F4")

    def test_search(self):
        _, req, _ = self.call(lambda a: a.search("Marks & Spencer"))
        self.assertEqual(req.get_method(), "GET")
        self.assertEqual(req.full_url, "https://api.vardic.dev/v1/companies/search?q=Marks+%26+Spencer")

    def test_vat_and_eori(self):
        _, req, _ = self.call(lambda a: a.vat("GB123456789"))
        self.assertEqual(req.full_url, "https://api.vardic.dev/v1/vat/GB123456789")
        _, req, _ = self.call(lambda a: a.eori("GB123456789000"))
        self.assertEqual(req.full_url, "https://api.vardic.dev/v1/eori/GB123456789000")

    def test_watch_minimal(self):
        _, req, _ = self.call(lambda a: a.watch("00445790", "https://example.com/hook"))
        self.assertEqual(req.get_method(), "POST")
        self.assertEqual(req.full_url, "https://api.vardic.dev/v1/watches")
        self.assertEqual(req.get_header("Content-type"), "application/json")
        self.assertEqual(json.loads(req.data), {"companyNumber": "00445790", "url": "https://example.com/hook"})

    def test_watch_with_events_and_digest(self):
        _, req, _ = self.call(lambda a: a.watch("00445790", "https://example.com/hook",
                                                events=("status_changed",), email_digest=True))
        self.assertEqual(json.loads(req.data), {"companyNumber": "00445790", "url": "https://example.com/hook",
                                                "events": ["status_changed"], "emailDigest": True})

    def test_list_watches(self):
        _, req, _ = self.call(lambda a: a.list_watches())
        self.assertEqual((req.get_method(), req.full_url), ("GET", "https://api.vardic.dev/v1/watches"))

    def test_delete_watch_encodes_id_and_handles_empty_body(self):
        patcher, fake = patch_urlopen(ok())
        with patcher:
            self.assertIsNone(make().delete_watch("w/1"))
        req = fake.requests[0]
        self.assertEqual(req.get_method(), "DELETE")
        self.assertEqual(req.full_url, "https://api.vardic.dev/v1/watches/w%2F1")

    def test_account(self):
        result, req, _ = self.call(lambda a: a.account(), {"plan": "free"})
        self.assertEqual(result, {"plan": "free"})
        self.assertEqual(req.full_url, "https://api.vardic.dev/v1/account")

    def test_custom_timeout_is_used(self):
        patcher, fake = patch_urlopen(ok({}))
        with patcher:
            make(timeout=3).account()
        self.assertEqual(fake.timeouts[0], 3)


class ErrorTests(unittest.TestCase):
    def test_maps_api_error_body(self):
        err = http_error(404, {"error": {"code": "company_not_found", "message": "No company found"}})
        patcher, _ = patch_urlopen(err)
        with patcher, self.assertRaises(VardicApiError) as cm:
            make().check("00000000")
        e = cm.exception
        self.assertEqual((e.status, e.code, str(e)), (404, "company_not_found", "No company found"))
        self.assertEqual(e.body["error"]["code"], "company_not_found")

    def test_falls_back_to_http_error_for_other_bodies(self):
        patcher, _ = patch_urlopen(http_error(502, raw=b"<html>bad gateway</html>"))
        with patcher, self.assertRaises(VardicApiError) as cm:
            make().check("00445790")
        e = cm.exception
        self.assertEqual((e.status, e.code, str(e)), (502, "http_error", "HTTP 502"))

    def test_vat_503_upstream_unavailable(self):
        patcher, _ = patch_urlopen(http_error(503, {"error": {"code": "upstream_unavailable", "message": "not open"}}))
        with patcher, self.assertRaises(VardicApiError) as cm:
            make().vat("GB123456789")
        self.assertEqual((cm.exception.status, cm.exception.code), (503, "upstream_unavailable"))

    def test_keeps_quota_code(self):
        patcher, _ = patch_urlopen(http_error(429, {"error": {"code": "quota_exceeded", "message": "used"}}))
        with patcher, self.assertRaises(VardicApiError) as cm:
            make().check("00445790")
        self.assertEqual((cm.exception.status, cm.exception.code), (429, "quota_exceeded"))

    def test_network_errors_pass_through(self):
        patcher, _ = patch_urlopen(OSError("connection refused"))
        with patcher, self.assertRaises(OSError):
            make().check("00445790")


if __name__ == "__main__":
    unittest.main()
