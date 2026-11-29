"""Search by name, then check the best match.

Run: VARDIC_API_KEY=vd_test_... python examples/search_and_check.py "Tesco"
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from uk_business_check import BusinessCheck  # noqa: E402

name = sys.argv[1] if len(sys.argv) > 1 else "Tesco"
api = BusinessCheck()

matches = api.search(name)["data"]["items"]
if not matches:
    sys.exit(f'No companies match "{name}"')
for m in matches:
    print(m["number"], " ", m["name"])

first = matches[0]
d = api.check(first["number"])["data"]
print(f"\n{d['company']['name']}: {d['company']['status']}, risk {d['risk']}")
