"""Live smoke test against https://suprsonic.ai using SUPRSONIC_API_KEY."""
import json
import os
import sys
import time
import urllib.request

API_KEY = os.environ.get("SUPRSONIC_API_KEY", "").strip()
BASE_URL = os.environ.get("SUPRSONIC_BASE_URL", "https://suprsonic.ai").rstrip("/")

if not API_KEY:
    print("Set SUPRSONIC_API_KEY first (100 free credits at https://suprsonic.ai/app/api).", file=sys.stderr)
    sys.exit(1)

def call(path: str, payload: dict) -> dict:
    t0 = time.perf_counter()
    req = urllib.request.Request(
        f"{BASE_URL}{path}",
        data=json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        ms = int((time.perf_counter() - t0) * 1000)
        data = json.loads(resp.read().decode())
        print(f"OK {path} ({resp.status}, {ms}ms) success={data.get('success')}")
        return data

if __name__ == "__main__":
    call("/v1/scrape", {"url": "https://example.com", "mode": "fast"})
    call("/v1/search", {"query": "unified api for ai agents", "mode": "serp", "num_results": 3})
    call("/v1/sites/intel", {"domain": "suprsonic.ai"})
    call("/v1/emails/verify", {"email": "support@suprsonic.ai"})
    print("All smoke checks passed.")
