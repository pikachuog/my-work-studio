"""
sync_drive.py — Reliable Google Drive sync helper for day1_luxury_watch.
Uses `gdrive mutate` and `gdrive readonly` to keep Drive in sync and record IDs in logs/gdrive_ids.json.
"""

import json
import pathlib
import re
import subprocess
import sys

PROJECT_ROOT = pathlib.Path(__file__).resolve().parent.parent
STATE_FILE = PROJECT_ROOT / "logs" / "gdrive_ids.json"
PROJECT_FOLDER_ID = "1RUor0msTGDqV1gY2Z4j3zSFcLSOtg1uR"


def run_gdrive(args):
    cmd = ["gdrive"] + args
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Command failed: {' '.join(cmd)}\nSTDOUT: {res.stdout}\nSTDERR: {res.stderr}")
    return res.stdout


def extract_id(output):
    # Match Google Drive IDs (25-45 alphanumeric/_/- chars) in common gdrive output formats
    for pat in [r'"id"\s*:\s*"([A-Za-z0-9_-]{20,})"', r'\(ID:\s*([A-Za-z0-9_-]{20,})\)', r'ID:\s*([A-Za-z0-9_-]{20,})', r'\b([0-9][A-Za-z0-9_-]{25,})\b']:
        m = re.search(pat, output)
        if m:
            return m.group(1)
    raise RuntimeError(f"Could not parse Drive ID from output:\n{output}")


def list_folder(folder_id):
    out = run_gdrive(["readonly", "ls", folder_id])
    items = {}
    for line in out.splitlines():
        parts = line.split()
        if len(parts) >= 3 and parts[0] != "ID" and not parts[0].startswith("---"):
            fid = parts[0]
            # Name might contain spaces before 'file' or 'folder'
            m = re.match(r'^([A-Za-z0-9_-]+)\s+(.+?)\s+(folder|file)\s+', line)
            if m:
                items[m.group(2).strip()] = m.group(1).strip()
    return items


def ensure_folder(name, parent_id, existing_map):
    if name in existing_map:
        return existing_map[name]
    out = run_gdrive(["mutate", "mkdir", name, "--parent", parent_id])
    fid = extract_id(out)
    existing_map[name] = fid
    return fid


def upload_or_update(local_path, parent_id, existing_map):
    name = local_path.name
    if name in existing_map:
        fid = existing_map[name]
        run_gdrive(["mutate", "update", fid, str(local_path)])
        print(f"  [UPDATED] {name} ({fid})")
        return fid
    out = run_gdrive(["mutate", "upload", str(local_path), "--parent", parent_id])
    fid = extract_id(out)
    existing_map[name] = fid
    print(f"  [UPLOADED] {name} ({fid})")
    return fid


def sync_up():
    top_items = list_folder(PROJECT_FOLDER_ID)
    subfolders = {}
    for sub in ["references", "assets", "scripts", "scenes", "previews", "renders", "logs", "checkpoints", "final"]:
        subfolders[sub] = ensure_folder(sub, PROJECT_FOLDER_ID, top_items)

    files = {}
    for top_file in ["day1_watch_colab_runner.ipynb", "project_config.json"]:
        p = PROJECT_ROOT / top_file
        if p.exists():
            files[top_file] = upload_or_update(p, PROJECT_FOLDER_ID, top_items)

    scripts_map = list_folder(subfolders["scripts"])
    for p in sorted((PROJECT_ROOT / "scripts").glob("*.py")):
        if p.name == "sync_drive.py":
            continue
        files[f"scripts/{p.name}"] = upload_or_update(p, subfolders["scripts"], scripts_map)

    refs_map = list_folder(subfolders["references"])
    for p in sorted((PROJECT_ROOT / "references").glob("*.png")):
        files[f"references/{p.name}"] = upload_or_update(p, subfolders["references"], refs_map)

    state = {
        "project_folder_id": PROJECT_FOLDER_ID,
        "subfolders": subfolders,
        "files": files,
    }
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)
    nb_id = files.get("day1_watch_colab_runner.ipynb", "")
    print(f"\nSYNC UP COMPLETE!")
    print(f"Colab Notebook URL: https://colab.research.google.com/drive/{nb_id}")


def pull_previews(prefix="s2_"):
    if not STATE_FILE.exists():
        raise RuntimeError("Missing gdrive_ids.json — run sync_up first.")
    with open(STATE_FILE, "r", encoding="utf-8") as f:
        state = json.load(f)

    # Pull previews
    prev_id = state["subfolders"]["previews"]
    prev_map = list_folder(prev_id)
    out_prev = PROJECT_ROOT / "previews"
    out_prev.mkdir(parents=True, exist_ok=True)
    pulled = []
    for name, fid in sorted(prev_map.items()):
        if not prefix or name.startswith(prefix):
            dst = out_prev / name
            run_gdrive(["readonly", "download", fid, "--output", str(dst)])
            pulled.append(str(dst))
            print(f"  [PULLED] previews/{name}")

    # Pull audit logs
    logs_id = state["subfolders"]["logs"]
    logs_map = list_folder(logs_id)
    out_logs = PROJECT_ROOT / "logs"
    for name, fid in sorted(logs_map.items()):
        if name.endswith(".json"):
            dst = out_logs / name
            run_gdrive(["readonly", "download", fid, "--output", str(dst)])
            print(f"  [PULLED] logs/{name}")
    return pulled


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "up"
    if mode == "up":
        sync_up()
    elif mode == "pull":
        pref = sys.argv[2] if len(sys.argv) > 2 else ""
        pull_previews(pref)
