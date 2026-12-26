import json
from pathlib import Path

ROOT = Path(r"c:\Users\hp\Desktop\My stuff\Work\My Work Studio\studio_pipeline")
sched = json.loads((ROOT / "08_music/_scene_schedule.json").read_text(encoding="utf-8"))
words_map = json.loads((ROOT / "04_voiceover/audio_vo/_word_timings.json").read_text(encoding="utf-8"))

HIGHLIGHT_WORDS = {
    "7:00", "am", "phone", "14-minute", "video", "last", "night", "replay", "dream", "dreams",
    "impossible", "neuroscientists", "sleeping", "brains", "fmri", "ai", "blurry", "scenes", "signals",
    "play", "static", "hallways", "bend", "strangers", "face", "invented", "decoder",
    "unsettling", "evaporate", "minutes", "rewrites", "file", "guess", "replacing", "memory", "memories",
    "month", "never", "happened", "trusting", "yours"
}

def merge_tts_tokens(raw_ws, base_sec):
    out = []
    i = 0
    while i < len(raw_ws):
        w = raw_ws[i]
        t0 = base_sec + w["start"]
        t1 = base_sec + w["end"]
        txt = w["word"]
        # f + M + R + I -> fMRI
        if txt == "f" and i + 3 < len(raw_ws) and raw_ws[i+1]["word"] == "M" and raw_ws[i+2]["word"] == "R" and raw_ws[i+3]["word"].startswith("I"):
            out.append({"word": "fMRI", "start": round(t0, 3), "end": round(base_sec + raw_ws[i+3]["end"], 3), "hi": True})
            i += 4; continue
        # A + I -> AI
        if txt == "A" and i + 1 < len(raw_ws) and raw_ws[i+1]["word"] == "I":
            out.append({"word": "AI", "start": round(t0, 3), "end": round(base_sec + raw_ws[i+1]["end"], 3), "hi": True})
            i += 2; continue
        # Seven + AM -> 7:00 AM
        if txt == "Seven" and i + 1 < len(raw_ws) and raw_ws[i+1]["word"].upper().startswith("AM"):
            out.append({"word": "7:00", "start": round(t0, 3), "end": round(t1, 3), "hi": True})
            i += 1; continue
        if txt == "fourteen-minute":
            txt = "14-minute"
        out.append({
            "word": txt,
            "start": round(t0, 3),
            "end": round(t1, 3),
            "hi": txt.lower().strip(".,?!:;—") in HIGHLIGHT_WORDS,
        })
        i += 1
    return out

phrases = []
for vo in sched["vo"]:
    ws = merge_tts_tokens(words_map.get(vo["vo_id"], []), vo["start_sec"])
    chunk = []
    for i, w in enumerate(ws):
        chunk.append(w)
        gap_next = (ws[i+1]["start"] - w["end"]) if i + 1 < len(ws) else 99.0
        big_gap = gap_next > 0.23
        if i == len(ws) - 1:
            phrases.append({"vo_id": vo["vo_id"], "scene_id": vo["scene_id"], "start": chunk[0]["start"], "end": round(chunk[-1]["end"] + 0.14, 3), "words": chunk})
            chunk = []
        elif big_gap and len(chunk) >= 2:
            phrases.append({"vo_id": vo["vo_id"], "scene_id": vo["scene_id"], "start": chunk[0]["start"], "end": round(chunk[-1]["end"] + 0.04, 3), "words": chunk})
            chunk = []
        elif len(chunk) >= 5:
            # Don't strand a lone trailing word like "dream" or "yours" on its own!
            if i + 1 == len(ws) - 1:
                continue
            phrases.append({"vo_id": vo["vo_id"], "scene_id": vo["scene_id"], "start": chunk[0]["start"], "end": round(chunk[-1]["end"] + 0.04, 3), "words": chunk})
            chunk = []

out_path = ROOT / "11_editor_assembly" / "full_movie" / "captions.json"
out_path.write_text(json.dumps({"total_sec": sched["total_sec"], "scenes": sched["scenes"], "phrases": phrases}, indent=2), encoding="utf-8")
print(f"CLEAN CAPTIONS BUILT: {len(phrases)} phrases")
for ph in phrases:
    print(f"  {ph['vo_id']} [{ph['start']:5.2f}-{ph['end']:5.2f}] " + " ".join(x["word"] for x in ph["words"]))
