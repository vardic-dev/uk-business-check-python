"""Receive company status and risk webhooks and check their signature.

Run: VARDIC_WEBHOOK_SECRET=whsec_... python examples/webhook_server.py
Then register the public URL of this server with api.watch(company_number, url).
"""
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from uk_business_check import verify_webhook  # noqa: E402

SECRET = os.environ.get("VARDIC_WEBHOOK_SECRET")
if not SECRET:
    sys.exit("Set VARDIC_WEBHOOK_SECRET")


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("content-length", 0)))  # verify the exact bytes
        if not verify_webhook(raw, self.headers.get("vardic-signature", ""), SECRET):
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b"bad signature")
            return
        event = json.loads(raw)
        print("Received", event.get("type"), event.get("data"))
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "3000"))
    print(f"Listening for webhooks on port {port}")
    HTTPServer(("", port), Handler).serve_forever()
