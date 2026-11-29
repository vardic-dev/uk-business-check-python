"""Test helpers: a fake urlopen that records requests and a webhook signer."""
import hashlib
import hmac
import io
import json
import time
import urllib.error
from unittest import mock


class FakeResponse:
    def __init__(self, body=b""):
        self._body = body

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def ok(payload=None):
    return FakeResponse(json.dumps(payload).encode() if payload is not None else b"")


def http_error(status, payload=None, raw=None):
    body = raw if raw is not None else json.dumps(payload if payload is not None else {}).encode()
    return urllib.error.HTTPError("https://api.vardic.dev/x", status, "error", {}, io.BytesIO(body))


def patch_urlopen(*results):
    """Patch urlopen to return each result in turn (the last repeats). Exceptions are raised."""
    queue = list(results)

    def fake(req, timeout=None):
        fake.requests.append(req)
        fake.timeouts.append(timeout)
        r = queue.pop(0) if len(queue) > 1 else queue[0]
        if isinstance(r, BaseException):
            raise r
        return r

    fake.requests = []
    fake.timeouts = []
    return mock.patch("urllib.request.urlopen", fake), fake


def sign(raw_body: bytes, secret: str, t=None) -> str:
    t = int(time.time()) if t is None else t
    v1 = hmac.new(secret.encode(), f"{t}.".encode() + raw_body, hashlib.sha256).hexdigest()
    return f"t={t},v1={v1}"
