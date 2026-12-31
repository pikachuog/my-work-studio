"""
Build locked timeline.json from 04_voiceover/vo_manifest.json for champagne_rocket_2027.
Computes exact word-synced shot boundaries, cues, pop-up CALLOUTs, and 1-3 word rolling captions.
"""
import json
import re
from pathlib import Path

PROJ = Path(__file__).resolve().parent
VO = json.loads((PROJ / "04_voiceover" / "vo_manifest.json").read_text(encoding="utf-8"))
WORDS = VO["all_words"]
PARTS = {p["vo_id"]: p for p in VO["vo_parts"]}
DUR = float(VO["total_duration_sec"])
FPS = 60


def find_word(vo_id: str, needle: str, nth: int = 0) -> dict:
    needle_clean = re.sub(r"[^a-z0-9]", "", needle.lower())
    hits = []
    for w in WORDS:
        if w["vo_id"] != vo_id:
            continue
        wc = re.sub(r"[^a-z0-9]", "", w["word"].lower())
        if wc == needle_clean or (len(needle_clean) >= 4 and needle_clean in wc):
            hits.append(w)
    if nth < len(hits):
        return hits[nth]
    raise RuntimeError(f"Word '{needle}' (nth={nth}) not found in {vo_id}")


# Exact spoken cue anchors
w_soda_mess = find_word("VO-01", "sticky")
w_if_rocket = find_word("VO-01", "If", nth=1)
w_rocket_shock = find_word("VO-01", "supersonic")
w_if_gas = find_word("VO-01", "If", nth=2)
w_dry_ice_hook = find_word("VO-01", "freezing")
w_so_champagne = find_word("VO-01", "So")
w_pop_hook = find_word("VO-01", "pop")

w_somehow = find_word("VO-02", "Somehow")
w_all_three = find_word("VO-02", "three")
w_inside = find_word("VO-02", "Inside")
w_tire = find_word("VO-02", "tire")
w_but_cork = find_word("VO-02", "But")
w_pops_free = find_word("VO-02", "pops")
w_so_hits = find_word("VO-02", "So")
w_mach_disk = find_word("VO-02", "Mach")
w_exact_same = find_word("VO-02", "exact")

w_vo3_start = PARTS["VO-03"]["place_at"]
w_minus130 = find_word("VO-03", "minus")
w_freezing_room = find_word("VO-03", "freezing")

w_vo4_start = PARTS["VO-04"]["place_at"]
w_millisecond = find_word("VO-04", "millisecond")
w_pop_catch = find_word("VO-04", "pop")

w_vo5a_start = PARTS["VO-05a"]["place_at"]
w_vo5a_end = PARTS["VO-05a"]["end_at"]
w_vo5b_start = PARTS["VO-05b"]["place_at"]
w_vo5b_end = PARTS["VO-05b"]["end_at"]

shots = [
    {"id": "SH-01", "name": "Hook 1 - Soda Can Mess",        "start": 0.000,                           "end": round(w_if_rocket["start"] - 0.03, 3)},
    {"id": "SH-02", "name": "Hook 2 - Rocket Shockwaves",    "start": round(w_if_rocket["start"] - 0.03, 3), "end": round(w_if_gas["start"] - 0.03, 3)},
    {"id": "SH-03", "name": "Hook 3 - Freezing Dry Ice",     "start": round(w_if_gas["start"] - 0.03, 3),    "end": round(w_so_champagne["start"] - 0.03, 3)},
    {"id": "SH-04", "name": "Champagne Reveal + All Three",  "start": round(w_so_champagne["start"] - 0.03, 3), "end": round(w_inside["start"] - 0.04, 3)},
    {"id": "SH-05", "name": "X-Ray Pressure vs 3x Car Tire", "start": round(w_inside["start"] - 0.04, 3),    "end": round(w_but_cork["start"] - 0.04, 3)},
    {"id": "SH-06A","name": "Supersonic Cork Blast Cutaway", "start": round(w_but_cork["start"] - 0.04, 3),  "end": round(w_so_hits["start"] - 0.04, 3)},
    {"id": "SH-06B","name": "Mach Disk + Rocket Comparison", "start": round(w_so_hits["start"] - 0.04, 3),   "end": round(w_vo3_start - 0.05, 3)},
    {"id": "SH-07", "name": "Adiabatic -130C Dry Ice Plume", "start": round(w_vo3_start - 0.05, 3),          "end": round(w_vo4_start - 0.05, 3)},
    {"id": "SH-08", "name": "Honest Catch <1ms Vanish",      "start": round(w_vo4_start - 0.05, 3),          "end": round(w_vo5a_start - 0.05, 3)},
    {"id": "SH-09", "name": "Midnight Rocket + 2027 Confetti","start": round(w_vo5a_start - 0.05, 3),        "end": DUR},
]

cues = {
    "soda_spray": round(w_soda_mess["start"] - 0.12, 3),
    "rocket_fire": round(w_rocket_shock["start"] - 0.25, 3),
    "gas_freeze": round(w_dry_ice_hook["start"] - 0.20, 3),
    "bottle_pop_tease": round(w_pop_hook["start"], 3),
    "pause1_start": round(PARTS["VO-01"]["end_at"], 3),
    "pause1_end": round(w_somehow["start"], 3),
    "all_three": round(w_all_three["start"] - 0.15, 3),
    "tire_compare": round(w_tire["start"] - 0.75, 3),
    "cork_blast": round(w_pops_free["start"] - 0.08, 3),
    "mach_disk": round(w_mach_disk["start"] - 0.10, 3),
    "rocket_inlay": round(w_exact_same["start"] - 0.08, 3),
    "minus_130": round(w_minus130["start"] - 0.12, 3),
    "dry_ice_freeze": round(w_freezing_room["start"] - 0.08, 3),
    "millisecond_flash": round(w_millisecond["start"] - 0.22, 3),
    "soft_puff": round(w_pop_catch["start"] - 0.05, 3),
    "pause2_start": round(w_vo5a_end, 3),
    "midnight_pop": round(w_vo5a_end + 0.08, 3),
    "happy_new_year": round(w_vo5b_start, 3),
    "happy_new_year_end": round(w_vo5b_end, 3),
}

# Build 1-3 word rolling captions (hidden during twist pauses and big finale banner!)
caption_groups = []
# Group words inside each VO part into crisp 1-3 word chunks respecting punctuation
for vp in VO["vo_parts"]:
    vid = vp["vo_id"]
    if vid == "VO-05b":
        # Big celebratory 2027 HAPPY NEW YEAR graphic replaces regular bottom caption!
        continue
    pwords = [w for w in WORDS if w["vo_id"] == vid]
    buf = []
    for idx, w in enumerate(pwords):
        buf.append(w)
        txt = w["word"]
        end_punct = txt.endswith((".", ",", "?", "!", "—"))
        max_len = 2 if sum(len(x["word"]) for x in buf) > 13 else 3
        if len(buf) >= max_len or end_punct or idx == len(pwords) - 1:
            g_start = buf[0]["start"]
            g_end = buf[-1]["end"]
            # Extend slightly to next word if within same part and close (<0.22s)
            if idx + 1 < len(pwords):
                nxt = pwords[idx + 1]["start"]
                if nxt - g_end < 0.22:
                    g_end = nxt - 0.01
            else:
                g_end = min(DUR, g_end + 0.10)
            caption_groups.append({
                "text": " ".join(x["word"] for x in buf),
                "start": round(g_start, 3),
                "end": round(g_end, 3),
            })
            buf = []

timeline = {
    "project_id": VO["project_id"],
    "slug": "champagne_rocket_2027",
    "fps": FPS,
    "width": 1080,
    "height": 1920,
    "duration_sec": DUR,
    "shots": shots,
    "cues": cues,
    "vo_parts": [
        {
            "vo_id": p["vo_id"],
            "file": p["file"],
            "place_at": p["place_at"],
            "end_at": p["end_at"],
            "duration_sec": p["duration_sec"],
            "wpm": p["wpm"],
        }
        for p in VO["vo_parts"]
    ],
    "caption_groups": caption_groups,
}

out_path = PROJ / "timeline.json"
out_path.write_text(json.dumps(timeline, indent=2), encoding="utf-8")
print(f"TIMELINE LOCKED: {out_path} | duration={DUR:.2f}s | shots={len(shots)} | captions={len(caption_groups)}")
for sh in shots:
    print(f"  {sh['id']:6s} {sh['start']:6.2f}s -> {sh['end']:6.2f}s ({sh['end']-sh['start']:4.2f}s)  {sh['name']}")
