import json
import urllib.request
from pathlib import Path

HDRS = {"User-Agent": "AntigravityStudio/1.0"}
ASSETS = Path(r"c:\Users\hp\Desktop\My stuff\Work\My Work Studio\studio_pipeline\11_editor_assembly\bedroom_3d_board\assets")
MODELS_DIR = ASSETS / "models"
TEX_DIR = ASSETS / "textures"
HDRI_DIR = ASSETS / "hdri"
CHARS_DIR = ASSETS / "characters"
for d in (MODELS_DIR, TEX_DIR, HDRI_DIR, CHARS_DIR):
    d.mkdir(parents=True, exist_ok=True)

def fetch_json(url: str):
    req = urllib.request.Request(url, headers=HDRS)
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode())

def download_file(url: str, dst: Path):
    if dst.exists() and dst.stat().st_size > 1000:
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers=HDRS)
    with urllib.request.urlopen(req, timeout=60) as r:
        dst.write_bytes(r.read())

def download_ph_model(asset_id: str, res: str = "1k"):
    out_dir = MODELS_DIR / asset_id
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest = fetch_json(f"https://api.polyhaven.com/files/{asset_id}")
    gltf_info = manifest.get("gltf", {}).get(res, {}).get("gltf")
    if not gltf_info:
        # fallback to 2k or first available
        for r in manifest.get("gltf", {}):
            if "gltf" in manifest["gltf"][r]:
                gltf_info = manifest["gltf"][r]["gltf"]
                res = r
                break
    if not gltf_info:
        print(f"SKIP MODEL {asset_id}: no gltf")
        return False
    main_dst = out_dir / f"{asset_id}.gltf"
    download_file(gltf_info["url"], main_dst)
    for rel, info in gltf_info.get("include", {}).items():
        download_file(info["url"], out_dir / rel)
    sz = sum(f.stat().st_size for f in out_dir.rglob("*") if f.is_file()) / (1024 * 1024)
    print(f"MODEL OK: {asset_id} ({res}, {sz:.2f} MB)")
    return True

def download_ph_texture(tex_id: str, res: str = "1k"):
    out_dir = TEX_DIR / tex_id
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest = fetch_json(f"https://api.polyhaven.com/files/{tex_id}")
    for map_name in ["Diffuse", "nor_gl", "Rough"]:
        entry = manifest.get(map_name, {}).get(res, {})
        fmt = entry.get("jpg") or entry.get("png")
        if fmt:
            ext = "jpg" if "jpg" in entry else "png"
            download_file(fmt["url"], out_dir / f"{map_name}.{ext}")
    print(f"TEX OK:   {tex_id} ({res})")

def download_ph_hdri(hdri_id: str, res: str = "1k"):
    out = HDRI_DIR / f"{hdri_id}.hdr"
    manifest = fetch_json(f"https://api.polyhaven.com/files/{hdri_id}")
    entry = manifest.get("hdri", {}).get(res, {}).get("hdr")
    if entry:
        download_file(entry["url"], out)
        print(f"HDRI OK:  {hdri_id} ({res}, {out.stat().st_size/1024/1024:.2f} MB)")

# 1. Detailed CC0 Bedroom Furniture & Props
model_list = [
    "GothicBed_01",
    "ClassicNightstand_01",
    "alarm_clock_01",
    "desk_lamp_arm_01",
    "modern_ceiling_lamp_01",
    "mid_century_lounge_chair",
    "potted_plant_01",
    "potted_plant_04",
    "wooden_bookshelf_worn",
    "decorative_book_set_01",
    "hanging_picture_frame_01",
    "hanging_picture_frame_02",
    "classic_laptop",
    "ceramic_vase_02",
    "throw_pillows_01",
    "wall_clock",
    "modern_wooden_cabinet",
]
for mid in model_list:
    try:
        download_ph_model(mid, "1k")
    except Exception as e:
        print(f"MODEL FAIL {mid}: {e}")

# 2. PBR Textures (check real IDs dynamically)
tex_catalog = fetch_json("https://api.polyhaven.com/assets?t=textures")
def pick_tex(substr):
    for k in sorted(tex_catalog):
        if substr in k.lower():
            return k
    return None

for q in ["laminate_floor", "oak_veneer_01", "plaster_grey", "dirty_carpet", "fabric_pattern_07"]:
    tid = q if q in tex_catalog else pick_tex(q.split("_")[0])
    if tid:
        try:
            download_ph_texture(tid, "1k")
        except Exception as e:
            print(f"TEX FAIL {tid}: {e}")

# 3. Morning interior HDRI
hdri_catalog = fetch_json("https://api.polyhaven.com/assets?t=hdris")
for hid in ["studio_small_09", "kiara_1_dawn", "cayley_interior", "lythwood_lounge"]:
    if hid in hdri_catalog:
        try:
            download_ph_hdri(hid, "1k")
            break
        except Exception as e:
            print(f"HDRI FAIL {hid}: {e}")

# 4. Rigged Humanoid GLBs from official Three.js repository (MIT)
three_chars = {
    "Xbot.glb": "https://raw.githubusercontent.com/mrdoob/three.js/master/examples/models/gltf/Xbot.glb",
    "Soldier.glb": "https://raw.githubusercontent.com/mrdoob/three.js/master/examples/models/gltf/Soldier.glb",
    "Michelle.glb": "https://raw.githubusercontent.com/mrdoob/three.js/master/examples/models/gltf/Michelle.glb",
}
for fname, url in three_chars.items():
    try:
        dst = CHARS_DIR / fname
        download_file(url, dst)
        print(f"CHAR OK:  {fname} ({dst.stat().st_size/1024/1024:.2f} MB)")
    except Exception as e:
        print(f"CHAR FAIL {fname}: {e}")

print("\nALL 3D ASSETS DOWNLOADED!")
