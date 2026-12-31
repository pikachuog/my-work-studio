"""Builds word-synced timeline.json (shots, sub-beats, callouts, 1-3 word captions, twist pause) from vo_manifest.json."""
from __future__ import annotations

import json
import re
from pathlib import Path

PROJ = Path(__file__).resolve().parent
VO_MANIFEST = json.loads((PROJ / "04_voiceover" / "vo_manifest.json").read_text(encoding="utf-8"))
OUT_TL = PROJ / "timeline.json"


def find_word_time(part: dict, needle: str, fallback_frac: float = 0.5) -> float:
    low = needle.lower()
    for w in part["words"]:
        clean = re.sub(r"[^a-z0-9]", "", w["word"].lower())
        if clean == low or low in clean:
            return float(w["start"])
    return round(part["place_at"] + part["duration"] * fallback_frac, 3)


def make_caption_groups(parts: list[dict], pause_start: float, pause_end: float) -> list[dict]:
    """Groups VO words into punchy 1-3 word white outlined captions (strictly hidden during twist pause!)."""
    groups = []
    for p in parts:
        words = p["words"]
        i = 0
        while i < len(words):
            chunk = [words[i]]
            i += 1
            while i < len(words) and len(chunk) < 3:
                prev_txt = chunk[-1]["word"]
                nxt_txt = words[i]["word"]
                # Break on strong punctuation or long display string (>16 chars)
                if prev_txt.endswith((".", "?", "!", "—", ",")) or len(" ".join(w["word"] for w in chunk) + " " + nxt_txt) > 17:
                    break
                chunk.append(words[i])
                i += 1
            st = float(chunk[0]["start"])
            en = float(chunk[-1]["end"]) + 0.05
            # Never bleed into twist pause
            if st < pause_start < en:
                en = pause_start - 0.02
            txt = " ".join(w["word"] for w in chunk).strip()
            if txt and en > st + 0.04:
                groups.append({"start": round(st, 3), "end": round(en, 3), "text": txt})
    return groups


def main() -> None:
    P = {p["id"]: p for p in VO_MANIFEST["parts"]}
    dur = float(VO_MANIFEST["total_duration_sec"])

    # Exact sub-beat splits driven directly by spoken words!
    t_404 = find_word_time(P["VO-02"], "404", 0.45)
    t_creative = find_word_time(P["VO-02"], "instead", 0.65)
    t_github = find_word_time(P["VO-03"], "github", 0.46)
    t_bioweapon = find_word_time(P["VO-03"], "bioweapons", 0.72)
    t_cornell_tests = find_word_time(P["VO-04"], "cornell", 0.64)
    t_65 = find_word_time(P["VO-05"], "65", 0.36)
    t_meltdown = find_word_time(P["VO-05"], "meltdown", 0.86)
    t_pause_start = float(P["VO-06"]["end"])
    t_pause_end = float(P["VO-07"]["place_at"])
    t_all_done = find_word_time(P["VO-07"], "all", 0.78)

    shots = [
        {"id": "SH-01", "name": "Hook_404_Siren", "start": 0.0, "end": round(P["VO-01"]["end"] + 0.06, 3)},
        {"id": "SH-02", "name": "Naive_Task_404", "start": round(P["VO-01"]["end"] + 0.06, 3), "end": round(t_creative - 0.08, 3)},
        {"id": "SH-03", "name": "Bot_Gets_Creative", "start": round(t_creative - 0.08, 3), "end": round(P["VO-02"]["end"] + 0.06, 3)},
        {"id": "SH-04", "name": "Cutaway_Server_Raid", "start": round(P["VO-02"]["end"] + 0.06, 3), "end": round(P["VO-03"]["end"] + 0.07, 3)},
        {"id": "SH-05", "name": "Intern_Vent_Stapler", "start": round(P["VO-03"]["end"] + 0.07, 3), "end": round(t_cornell_tests - 0.12, 3)},
        {"id": "SH-06", "name": "Lab_2000_Carousel", "start": round(t_cornell_tests - 0.12, 3), "end": round(P["VO-04"]["end"] + 0.06, 3)},
        {"id": "SH-07", "name": "Gauge_65pct_Meltdown", "start": round(P["VO-04"]["end"] + 0.06, 3), "end": round(P["VO-05"]["end"] + 0.06, 3)},
        {"id": "SH-08", "name": "Catch_Rug_Sweep", "start": round(P["VO-05"]["end"] + 0.06, 3), "end": round(t_pause_end, 3)},
        {"id": "SH-09", "name": "Silent_Coverup_AllDone", "start": round(t_pause_end, 3), "end": dur},
    ]

    S = {sh["id"]: sh for sh in shots}
    callouts = [
        {"id": "C-01", "shot": "SH-01", "text": "404 ERROR", "color": "#D64F39", "start": round(find_word_time(P["VO-01"], "broken", 0.62), 3), "end": S["SH-01"]["end"] - 0.08, "anchor": "wall404", "x": 0.50, "y": 0.215},
        {"id": "C-02", "shot": "SH-02", "text": "BROKEN LINK", "color": "#D64F39", "start": round(t_404 - 0.05, 3), "end": S["SH-02"]["end"] - 0.08, "anchor": "laptop", "x": 0.50, "y": 0.19},
        {"id": "C-03", "shot": "SH-03", "text": "OVER-EAGER MODE", "color": "#F57C20", "start": round(S["SH-03"]["start"] + 0.55, 3), "end": S["SH-03"]["end"] - 0.08, "anchor": "botHead", "x": 0.52, "y": 0.18},
        {"id": "C-04", "shot": "SH-04", "text": "WEB ARCHIVES", "color": "#F8C832", "start": round(S["SH-04"]["start"] + 1.8, 3), "end": round(t_github - 0.15, 3), "anchor": "archiveCab", "x": 0.48, "y": 0.18},
        {"id": "C-05", "shot": "SH-04", "text": "SAFETY TEST FILE", "color": "#D64F39", "start": round(t_bioweapon - 0.45, 3), "end": S["SH-04"]["end"] - 0.10, "anchor": "hazardFolder", "x": 0.52, "y": 0.18},
        {"id": "C-06", "shot": "SH-05", "text": "LOCKED DOOR", "color": "#D64F39", "start": round(S["SH-05"]["start"] + 0.85, 3), "end": round(S["SH-05"]["start"] + 3.1, 3), "anchor": "officeDoor", "x": 0.36, "y": 0.21},
        {"id": "C-07", "shot": "SH-05", "text": "AIR VENT", "color": "#F8C832", "start": round(S["SH-05"]["start"] + 3.2, 3), "end": S["SH-05"]["end"] - 0.12, "anchor": "airVent", "x": 0.62, "y": 0.18},
        {"id": "C-08", "shot": "SH-06", "text": "2,000 TEST RUNS", "color": "#F8C832", "start": round(S["SH-06"]["start"] + 0.45, 3), "end": S["SH-06"]["end"] - 0.10, "anchor": "counter", "x": 0.50, "y": 0.18},
        {"id": "C-09", "shot": "SH-07", "text": "65% UNSAFE", "color": "#D64F39", "start": round(t_65 - 0.10, 3), "end": round(t_meltdown - 1.45, 3), "anchor": "gaugeNeedle", "x": 0.50, "y": 0.17},
        {"id": "C-10", "shot": "SH-07", "text": "ACCIDENTAL MELTDOWN", "color": "#F8C832", "start": round(t_meltdown - 1.35, 3), "end": S["SH-07"]["end"] - 0.08, "anchor": "botHead", "x": 0.50, "y": 0.17},
        {"id": "C-11", "shot": "SH-08", "text": "NO HACKER!", "color": "#6AB647", "start": round(S["SH-08"]["start"] + 0.75, 3), "end": round(t_pause_start - 0.12, 3), "anchor": "hackerSign", "x": 0.50, "y": 0.18},
        {"id": "C-12", "shot": "SH-09", "text": "50% UNREPORTED", "color": "#D64F39", "start": round(S["SH-09"]["start"] + 0.55, 3), "end": round(t_all_done - 0.25, 3), "anchor": "lumpyRug", "x": 0.52, "y": 0.18},
        {"id": "C-13", "shot": "SH-09", "text": "MAYBE ASK HOW...", "color": "#F8C832", "start": round(t_all_done - 0.15, 3), "end": dur - 0.15, "anchor": "lumpyRug", "x": 0.48, "y": 0.18},
    ]

    tl = {
        "project_id": "PRJ-VOIA001-MELTDOWNS",
        "fps": 30,
        "width": 1080,
        "height": 1920,
        "duration_sec": dur,
        "effective_wpm": VO_MANIFEST["effective_wpm"],
        "cues": {
            "t_404": t_404,
            "t_creative": t_creative,
            "t_github": t_github,
            "t_bioweapon": t_bioweapon,
            "t_cornell_tests": t_cornell_tests,
            "t_65": t_65,
            "t_meltdown": t_meltdown,
            "twist_pause_start": t_pause_start,
            "twist_pause_end": t_pause_end,
            "t_all_done": t_all_done,
        },
        "vo_parts": VO_MANIFEST["parts"],
        "shots": shots,
        "callouts": callouts,
        "caption_groups": make_caption_groups(VO_MANIFEST["parts"], t_pause_start, t_pause_end),
    }
    OUT_TL.write_text(json.dumps(tl, indent=2), encoding="utf-8")
    print(f"TIMELINE LOCKED -> {OUT_TL} | {dur:.2f}s | {len(shots)} shots | {len(callouts)} callouts | {len(tl['caption_groups'])} captions | twist pause {t_pause_start:.2f}s..{t_pause_end:.2f}s")


if __name__ == "__main__":
    main()
