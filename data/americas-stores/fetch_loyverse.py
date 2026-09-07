#!/usr/bin/env python3
"""Read-only Loyverse pull (GET only). Token comes from LOYVERSE_TOKEN env var; never stored."""
import json, os, sys, time, urllib.request, urllib.parse

BASE = "https://api.loyverse.com/v1.0"
TOKEN = os.environ.get("LOYVERSE_TOKEN")
if not TOKEN:
    sys.exit("LOYVERSE_TOKEN not set")
OUT = os.path.join(os.path.dirname(__file__), "..", "loyverse")
os.makedirs(OUT, exist_ok=True)

def get(path, params=None):
    url = BASE + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + TOKEN, "Accept": "application/json"})
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429 or e.code >= 500:
                time.sleep(2 ** attempt)
                continue
            raise
    raise RuntimeError("giving up on " + url)

def paged(path, key, params=None):
    params = dict(params or {})
    params["limit"] = 250
    rows, cursor = [], None
    while True:
        p = dict(params)
        if cursor:
            p["cursor"] = cursor
        data = get(path, p)
        rows.extend(data.get(key, []))
        cursor = data.get("cursor")
        print(f"  {path}: {len(rows)} rows", file=sys.stderr)
        if not cursor:
            return rows

def save(name, obj):
    with open(os.path.join(OUT, name), "w") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    print(f"wrote {name}", file=sys.stderr)

save("merchant.json", get("/merchant"))
save("stores.json", paged("/stores", "stores"))
save("categories.json", paged("/categories", "categories"))
save("suppliers.json", paged("/suppliers", "suppliers"))
save("payment_types.json", paged("/payment_types", "payment_types"))
save("items.json", paged("/items", "items"))
save("inventory.json", paged("/inventory", "inventory_levels"))
save("receipts_since_2026-05-01.json", paged("/receipts", "receipts", {"created_at_min": "2026-05-01T00:00:00.000Z"}))
