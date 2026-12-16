import json
import re
import sys

log_path = sys.argv[1]
txt = open(log_path, encoding="utf-8").read()

# Extract JSON object returned under ### Result
m = re.search(r"### Result\s*(\{[\s\S]*?\})\s*(?:###|$)", txt)
if not m:
    # fallback: find first { to last }
    i, j = txt.find("{"), txt.rfind("}")
    if i == -1 or j == -1:
        print("ERROR: Could not locate JSON result in", log_path)
        sys.exit(1)
    raw = txt[i : j + 1]
else:
    raw = m.group(1)

data = json.loads(raw)
res_path = r"E:\trueguard\TRUEGUARD_Citation_Verification\scholar_results.json"
existing = json.load(open(res_path, encoding="utf-8"))
by_key = {r["key"]: r for r in existing}
for r in data.get("results", []):
    by_key[r["key"]] = r
merged = sorted(by_key.values(), key=lambda x: x["index"])
open(res_path, "w", encoding="utf-8").write(json.dumps(merged, indent=2, ensure_ascii=False))

print(f"Blocked: {data.get('blocked')} | Batch added: {len(data.get('results', []))} | Total saved: {len(merged)}/43")
if data.get("blocked"):
    print("BLOCKED AT:", data.get("stage"), data.get("blocked_at"))
for r in data.get("results", []):
    print(f"  {r['index']:02d}. [{r['key']}] {r['status']} | {r['matched_title'][:70]}")
