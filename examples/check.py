"""Check one company and print its status, filings and risk flags.

Run: VARDIC_API_KEY=vd_test_... python examples/check.py 00445790
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from uk_business_check import BusinessCheck, VardicApiError  # noqa: E402

number = sys.argv[1] if len(sys.argv) > 1 else "00445790"
api = BusinessCheck()  # reads VARDIC_API_KEY

try:
    d = api.check(number)["data"]
except VardicApiError as e:
    if e.code == "company_not_found":
        sys.exit(f"No company found for {number}")
    raise

c = d["company"]
print(f"{c['name']}: {c['status']}, {c['ageYears']} years old")
print("Accounts overdue:", c["accounts"]["overdue"])
print("Risk:", d["risk"])
for f in d["flags"]:
    print(f"- {f['severity']}: {f['message']}")
