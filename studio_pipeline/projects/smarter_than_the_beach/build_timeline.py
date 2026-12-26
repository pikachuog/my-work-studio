"""
VO-First Timeline Builder v2 ('vo_agent' + 'storyboard_agent')
Applies pitch-preserving FFmpeg atempo (1.18x on VO-03..VO-09, 1.0x on VO-01..VO-02 hook)
so pacing hits crisp Spare Earths target (~195-210 WPM, ~69s total!), then writes:
  - 04_voiceover/audio_vo/VO-XX_paced.wav (48 kHz mono clean trimmed dry stems)
  - 04_voiceover/vo_manifest.json
  - timeline.json (exact frame-locked word timings, shots, cues, captions!)
  - 03_storyboard/storyboard.json
"""
import json
import subprocess
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
VO_DIR = ROOT / "04_voiceover" / "audio_vo"
SR = 48000

SEGMENTS = [
    ("VO-01", "SC-01", 1.00, 0.00, "Your phone's brain is made from sand."),
    ("VO-02", "SC-01", 1.00, 0.62, "And it's still smarter than the beach."),
    ("VO-03", "SC-02", 1.20, 0.16, "So scoop up a bucket and melt it, right? But regular beach sand is packed with junk: iron, dust, and crushed shells. One stray metal atom ruins the chip."),
    ("VO-04", "SC-03", 1.20, 0.10, "So factories grab high-purity quartz rock and bake it with carbon past two thousand degrees. That strips out oxygen and leaves shiny silicon, about ninety-eight percent pure."),
    ("VO-05", "SC-04", 1.20, 0.10, "But for a processor, ninety-eight percent is basically mud. Like spotting one wrong speck in a whole bathtub of sand. So they turn it into gas and distill it repeatedly until it's nine-nines pure."),
    ("VO-06", "SC-05", 1.20, 0.10, "But the atoms are still scrambled. So they melt it again, dip in one tiny seed crystal, and slowly spin-pull it upward into a single flawless pillar. That's the Czochralski process."),
    ("VO-07", "SC-06", 1.20, 0.10, "Diamond wires slice that pillar into mirror-flat wafers. But how do you pack billions of switches onto a fingernail? So machines bounce invisible extreme ultraviolet light at thirteen-point-five nanometers through mirrors, printing microscopic transistors."),
    ("VO-08", "SC-08", 1.20, 0.10, "So what's the catch? One advanced fab uses enough power for a small town, drinks millions of gallons of water a day, and a single speck of dust can kill a wafer."),
    ("VO-09", "SC-09", 1.12, 0.44, "Turns out, turning sand into a genius takes a miracle. So the beach gets to stay retired."),
]


def active_bounds(mp3_path: Path):
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(mp3_path),
        "-f", "f32le", "-ar", str(SR), "-ac", "1", "pipe:1"
    ])
    y = np.frombuffer(raw, dtype=np.float32)
    pk = float(np.max(np.abs(y)) + 1e-9)
    idx = np.where(np.abs(y) > pk * 0.03)[0]
    t0 = max(0.0, (idx[0] / SR) - 0.02) if len(idx) else 0.0
    t1 = min(len(y) / SR, (idx[-1] / SR) + 0.05) if len(idx) else len(y) / SR
    return round(t0, 3), round(t1, 3)


def make_paced_wav(mp3_path: Path, out_wav: Path, t0: float, t1: float, tempo: float):
    af = f"atrim=start={t0:.3f}:end={t1:.3f},asetpts=PTS-STARTPTS"
    if abs(tempo - 1.0) > 0.01:
        af += f",atempo={tempo:.3f}"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", str(mp3_path),
        "-af", af, "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s24le", str(out_wav)
    ], check=True)
    dur_str = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=nw=1:nk=1", str(out_wav)
    ], text=True).strip()
    return float(dur_str)


def make_caption_groups(words):
    groups = []
    cur = []
    for w in words:
        cand = " ".join([x["word"] for x in cur] + [w["word"]])
        break_punct = cur and (cur[-1]["word"].endswith((".", "?", "!", ":")))
        if cur and ((len(cur) >= 2 and len(cand) > 13) or len(cur) >= 3 or break_punct):
            groups.append({"text": " ".join(x["word"] for x in cur), "start": round(cur[0]["start"], 3), "end": round(w["start"], 3)})
            cur = [w]
        else:
            cur.append(w)
    if cur:
        groups.append({"text": " ".join(x["word"] for x in cur), "start": round(cur[0]["start"], 3), "end": round(cur[-1]["end"] + 0.14, 3)})
    return groups


cursor = 0.0
vo_parts = []
all_words = []
manifest_lines = []

for vid, sc_id, tempo, gap_before, txt in SEGMENTS:
    mp3 = VO_DIR / f"{vid}.mp3"
    wj = VO_DIR / f"{vid}_words.json"
    paced_wav = VO_DIR / f"{vid}_paced.wav"
    t0, t1 = active_bounds(mp3)
    dur = round(make_paced_wav(mp3, paced_wav, t0, t1, tempo), 3)
    place_at = 0.08 if vid == "VO-01" else round(cursor + gap_before, 3)
    end_at = round(place_at + dur, 3)
    cursor = end_at

    words_raw = json.loads(wj.read_text(encoding="utf-8"))
    seg_words = []
    for w in words_raw:
        ws = round(place_at + max(0.0, (w["start"] - t0) / tempo), 3)
        we = round(place_at + min(dur + 0.03, max(0.04, (w["end"] - t0) / tempo)), 3)
        seg_words.append({"word": w["word"], "start": ws, "end": max(ws + 0.04, we)})
    all_words.extend(seg_words)

    vo_parts.append({
        "vo_id": vid, "scene_id": sc_id,
        "file": f"04_voiceover/audio_vo/{vid}_paced.wav",
        "place_at": place_at, "end_at": end_at, "duration_sec": dur,
        "tempo": tempo, "word_count": len(seg_words),
    })
    manifest_lines.append({
        "vo_id": vid, "scene_id": sc_id, "start_sec": place_at, "end_sec": end_at,
        "duration_sec": dur, "tempo": tempo, "text": txt,
        "wpm": round(len(seg_words) / (dur / 60.0), 1),
    })

TOTAL_DUR = round(cursor + 0.72, 2)
vmap = {p["vo_id"]: p for p in vo_parts}


def word_t(vo_id, substr, fallback):
    vp = vmap[vo_id]
    for w in all_words:
        if w["start"] >= vp["place_at"] - 0.05 and w["end"] <= vp["end_at"] + 0.12:
            if substr.lower() in w["word"].lower():
                return w["start"]
    return fallback


# Dynamic shot boundaries locked strictly to paced VO
t_hook_sh2 = word_t("VO-01", "made", 1.15) - 0.06
t_hook_sh3 = vmap["VO-01"]["end_at"] + 0.02
t_hook_sh4 = vmap["VO-02"]["place_at"] - 0.04
t_sc02 = vmap["VO-03"]["place_at"] - 0.05
t_sc03 = vmap["VO-04"]["place_at"] - 0.05
t_sc04 = vmap["VO-05"]["place_at"] - 0.05
t_sc04_tub = word_t("VO-05", "bathtub", t_sc04 + 2.6) - 1.05
t_sc04_gas = word_t("VO-05", "gas", t_sc04 + 5.2) - 0.80
t_sc05 = vmap["VO-06"]["place_at"] - 0.05
t_sc06_slice = vmap["VO-07"]["place_at"] - 0.05
t_sc07_euv = word_t("VO-07", "billions", t_sc06_slice + 2.4) - 0.50
t_sc08 = vmap["VO-08"]["place_at"] - 0.05
t_sc08_pause = vmap["VO-08"]["end_at"] + 0.02
t_sc09 = vmap["VO-09"]["place_at"] - 0.05

shots = [
    {"id": "SH-01", "scene": "SC-01", "env": "ENV-01", "name": "Hook X-Ray Phone",          "start": 0.00, "end": round(t_hook_sh2, 3)},
    {"id": "SH-02", "scene": "SC-01", "env": "ENV-01", "name": "Sand Spiral To Chip",       "start": round(t_hook_sh2, 3), "end": round(t_hook_sh3, 3)},
    {"id": "SH-03", "scene": "SC-01", "env": "ENV-01", "name": "Hook Twist Pause Click",    "start": round(t_hook_sh3, 3), "end": round(t_hook_sh4, 3)},
    {"id": "SH-04", "scene": "SC-01", "env": "ENV-01", "name": "Hook Wave Punchline",       "start": round(t_hook_sh4, 3), "end": round(t_sc02, 3)},
    {"id": "SH-05", "scene": "SC-02", "env": "ENV-01", "name": "Bucket Fail & Impurities",  "start": round(t_sc02, 3), "end": round(t_sc03, 3)},
    {"id": "SH-06", "scene": "SC-03", "env": "ENV-02", "name": "Quartz + 2000C Furnace",    "start": round(t_sc03, 3), "end": round(t_sc04, 3)},
    {"id": "SH-07", "scene": "SC-04", "env": "ENV-02", "name": "98% Mud Verdict",           "start": round(t_sc04, 3), "end": round(t_sc04_tub, 3)},
    {"id": "SH-08", "scene": "SC-04", "env": "ENV-02", "name": "Bathtub Analogy (1 in 1B)", "start": round(t_sc04_tub, 3), "end": round(t_sc04_gas, 3)},
    {"id": "SH-09", "scene": "SC-04", "env": "ENV-02", "name": "Gas Distillation 9N",       "start": round(t_sc04_gas, 3), "end": round(t_sc05, 3)},
    {"id": "SH-10", "scene": "SC-05", "env": "ENV-02", "name": "Czochralski Crystal Pull",  "start": round(t_sc05, 3), "end": round(t_sc06_slice, 3)},
    {"id": "SH-11", "scene": "SC-06", "env": "ENV-02", "name": "Diamond Wire Wafer Slice",  "start": round(t_sc06_slice, 3), "end": round(t_sc07_euv, 3)},
    {"id": "SH-12", "scene": "SC-07", "env": "ENV-03", "name": "EUV 13.5nm Lithography",    "start": round(t_sc07_euv, 3), "end": round(t_sc08, 3)},
    {"id": "SH-13", "scene": "SC-08", "env": "ENV-02", "name": "Fab Cost Trade-Off",        "start": round(t_sc08, 3), "end": round(t_sc08_pause, 3)},
    {"id": "SH-14", "scene": "SC-09", "env": "ENV-01", "name": "Retired Beach Bookend",     "start": round(t_sc08_pause, 3), "end": TOTAL_DUR},
]

cues = {
    "brain": word_t("VO-01", "brain", 0.65),
    "sand": word_t("VO-01", "sand", 1.50),
    "beach_hit": word_t("VO-02", "beach", 4.10),
    "junk": word_t("VO-03", "junk", t_sc02 + 2.4),
    "ruins": word_t("VO-03", "ruins", t_sc02 + 5.2),
    "furnace_2000": word_t("VO-04", "thousand", t_sc03 + 2.8),
    "silicon_98": word_t("VO-04", "ninety", t_sc03 + 5.4),
    "mud": word_t("VO-05", "mud", t_sc04 + 1.5),
    "bathtub": word_t("VO-05", "bathtub", t_sc04_tub + 1.0),
    "nine_nines": word_t("VO-05", "nine", t_sc04_gas + 1.8),
    "seed": word_t("VO-06", "seed", t_sc05 + 2.4),
    "czochralski": word_t("VO-06", "czochralski", t_sc05 + 5.0),
    "wafers": word_t("VO-07", "wafers", t_sc06_slice + 1.4),
    "euv": word_t("VO-07", "ultraviolet", t_sc07_euv + 2.2),
    "nm_135": word_t("VO-07", "thirteen", t_sc07_euv + 3.2),
    "transistors": word_t("VO-07", "transistors", t_sc07_euv + 5.2),
    "power": word_t("VO-08", "power", t_sc08 + 1.5),
    "water": word_t("VO-08", "water", t_sc08 + 3.0),
    "dust": word_t("VO-08", "dust", t_sc08 + 4.5),
    "retired": word_t("VO-09", "retired", t_sc09 + 2.4),
}

captions = make_caption_groups(all_words)
total_words = len(all_words)
total_speech_sec = sum(p["duration_sec"] for p in vo_parts)
avg_wpm = round(total_words / (total_speech_sec / 60.0), 1)

timeline = {
    "project_id": "STB-002",
    "fps": 30,
    "width": 1080,
    "height": 1920,
    "duration_sec": TOTAL_DUR,
    "total_words": total_words,
    "avg_speech_wpm": avg_wpm,
    "vo_parts": vo_parts,
    "words": all_words,
    "caption_groups": captions,
    "shots": shots,
    "cues": cues,
}

(ROOT / "timeline.json").write_text(json.dumps(timeline, indent=2), encoding="utf-8")
(ROOT / "04_voiceover" / "vo_manifest.json").write_text(json.dumps({
    "project_id": "STB-002", "voice": "Liam (TX3LPaxmHKxFdv7VOQHJ)",
    "total_duration_sec": TOTAL_DUR, "total_words": total_words,
    "avg_speech_wpm": avg_wpm, "lines": manifest_lines,
}, indent=2), encoding="utf-8")
(ROOT / "03_storyboard" / "storyboard.json").write_text(json.dumps({
    "project_id": "STB-002", "scale_policy": "reduced_diorama_v2",
    "shots": shots, "cues": cues,
}, indent=2), encoding="utf-8")

print(f"PACED TIMELINE LOCKED: {TOTAL_DUR:.2f}s | {total_words} words | {avg_wpm} WPM | {len(shots)} shots")
for sh in shots:
    print(f"  {sh['id']} [{sh['env']}] {sh['start']:6.2f} -> {sh['end']:6.2f}s ({sh['end']-sh['start']:4.2f}s) | {sh['name']}")
