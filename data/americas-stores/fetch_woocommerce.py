#!/usr/bin/env python3
"""Read-only WooCommerce Store API pull (public, no auth)."""
import json, os, sys, time, urllib.request, urllib.parse

BASE = "https://americasstores.com/wp-json/wc/store/v1"
OUT = os.path.join(os.path.dirname(__file__), "..", "woocommerce")
os.makedirs(OUT, exist_ok=True)

def get(path, params=None):
    url = BASE + path + ("?" + urllib.parse.urlencode(params) if params else "")
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "americas-stores-audit/1.0"})
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r), dict(r.headers)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504):
                time.sleep(2 ** attempt); continue
            raise
    raise RuntimeError(url)

def save(name, obj):
    with open(os.path.join(OUT, name), "w") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    print(f"wrote {name}", file=sys.stderr)

products, page = [], 1
while True:
    rows, hdr = get("/products", {"per_page": 100, "page": page})
    products.extend(rows)
    total_pages = int(hdr.get("X-WP-TotalPages", hdr.get("x-wp-totalpages", 1)))
    print(f"  products page {page}/{total_pages}: {len(products)}", file=sys.stderr)
    if page >= total_pages or not rows:
        break
    page += 1
save("products.json", products)

cats, _ = get("/products/categories", {"per_page": 100})
save("categories.json", cats)

variations = []
for p in products:
    for vid in p.get("variations") or []:
        v, _ = get(f"/products/{vid['id'] if isinstance(vid, dict) else vid}")
        variations.append(v)
print(f"  variations: {len(variations)}", file=sys.stderr)
save("variations.json", variations)
