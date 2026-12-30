import json
import urllib.request
from pathlib import Path

env_p = Path(r"c:\Users\hp\Desktop\My stuff\Work\My Work Studio\.env")
key = ""
for ln in env_p.read_text(encoding="utf-8").splitlines():
    if ln.strip().startswith("ELEVENLABS_API_KEY="):
        key = ln.split("=", 1)[1].strip().strip('"').strip("'")
        break

if not key:
    raise SystemExit("ELEVENLABS_API_KEY not found in root .env")

req = urllib.request.Request("https://api.elevenlabs.io/v1/user/subscription", headers={"xi-api-key": key})
with urllib.request.urlopen(req, timeout=20) as r:
    sub = json.loads(r.read().decode())
print(f"TIER: {sub.get('tier')} | USED: {sub.get('character_count')} / {sub.get('character_limit')}")

req2 = urllib.request.Request("https://api.elevenlabs.io/v1/voices", headers={"xi-api-key": key})
with urllib.request.urlopen(req2, timeout=20) as r:
    vs = json.loads(r.read().decode())["voices"]
print(f"TOTAL VOICES: {len(vs)}")
for v in vs:
    lab = v.get("labels", {})
    if lab.get("gender") == "male" or v["name"] in ("Brian", "Daniel", "Adam", "George", "Liam", "Eric", "Chris", "Charlie"):
        print(f"{v['voice_id']} | {v['name']} | {lab.get('accent','')} | {lab.get('age','')} | {lab.get('use_case','')} | {lab.get('description','')}")
