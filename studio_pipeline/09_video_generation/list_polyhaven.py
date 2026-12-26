import json
import urllib.request
from pathlib import Path

HDRS = {"User-Agent": "AntigravityStudio/1.0"}

def fetch_json(url: str):
    req = urllib.request.Request(url, headers=HDRS)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())

models = fetch_json("https://api.polyhaven.com/assets?t=models")
print(f"TOTAL MODELS: {len(models)}")
kws = ["bed", "night", "lamp", "alarm", "clock", "chair", "plant", "desk", "table", "book", "shelf", "sofa", "pillow", "mug", "frame", "picture", "vase", "cabinet", "drawer", "laptop", "phone", "pot", "bottle", "curtain", "armchair"]
for k in sorted(models):
    nm = (k + " " + models[k].get("name", "")).lower()
    if any(w in nm for w in kws):
        print(f"  MODEL: {k:34s} | {models[k].get('name','')}")

hdris = fetch_json("https://api.polyhaven.com/assets?t=hdris")
print(f"\nTOTAL HDRIs: {len(hdris)}")
for k in sorted(hdris):
    if any(w in k.lower() for w in ["bedroom", "apartment", "studio", "room", "interior", "morning", "sunrise", "window"]):
        print(f"  HDRI:  {k:34s} | {hdris[k].get('name','')}")

texs = fetch_json("https://api.polyhaven.com/assets?t=textures")
print(f"\nTOTAL TEXTURES: {len(texs)}")
for k in sorted(texs):
    if any(w in k.lower() for w in ["wood_floor", "oak_veneer", "plaster", "fabric", "linen", "carpet", "laminate_floor", "plank_floor"]):
        print(f"  TEX:   {k:34s} | {texs[k].get('name','')}")
