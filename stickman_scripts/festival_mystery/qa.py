"""Full quantitative & visual QA audit for 'THE FESTIVAL THAT STEALS CHILDREN'."""

import json, math, os, re, subprocess, wave
import numpy as np

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE_DIR, "out")
FINAL_MP4 = os.path.join(OUT_DIR, "festival_final.mp4")
QA_DIR = os.path.join(OUT_DIR, "qa_frames")
os.makedirs(QA_DIR, exist_ok=True)


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def main():
    assert os.path.exists(FINAL_MP4), f"Missing {FINAL_MP4}"
    meta = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", FINAL_MP4]).stdout)
    v = next(s for s in meta["streams"] if s["codec_type"] == "video")
    a = next(s for s in meta["streams"] if s["codec_type"] == "audio")
    print("=" * 66)
    print(f"[VIDEO] {v['width']}x{v['height']} | {v['r_frame_rate']} fps | {v['codec_name']} ({v.get('codec_tag_string')}) | {v['pix_fmt']} | cs={v.get('color_space')} | dur={float(v['duration']):.3f}s")
    print(f"[AUDIO] {a['codec_name']} | {a['sample_rate']} Hz | {a['channels']} ch | dur={float(a['duration']):.3f}s")
    print(f"[FILE]  {os.path.getsize(FINAL_MP4)/1048576:.2f} MB")

    dec = run(["ffmpeg", "-v", "error", "-i", FINAL_MP4, "-f", "null", "-"])
    print(f"[DECODE] exit={dec.returncode} errors={len(dec.stderr.strip())}")

    bf = run(["ffmpeg", "-hide_banner", "-i", FINAL_MP4, "-vf", "blackdetect=d=0.5:pix_th=0.04", "-an", "-f", "null", "-"])
    blacks = re.findall(r"black_start:[0-9.]+ black_end:[0-9.]+", bf.stderr)
    print(f"[BLACKDETECT] hits={len(blacks)} {blacks[:5]}")

    eb = run(["ffmpeg", "-hide_banner", "-i", FINAL_MP4, "-af", "ebur128=peak=true", "-f", "null", "-"])
    summ = eb.stderr.split("Summary:")[-1] if "Summary:" in eb.stderr else eb.stderr[-400:]
    for ln in summ.splitlines():
        if any(k in ln for k in ("I:", "LRA:", "Peak:")):
            print("[EBUR128]", ln.strip())

    with wave.open(os.path.join(OUT_DIR, "sound_master.wav"), "rb") as wf:
        raw = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    st = raw.reshape(-1, 2)
    clipped = int(np.sum(np.abs(st) >= 0.999))
    corr = float(np.corrcoef(st[:, 0], st[:, 1])[0, 1])
    print(f"[STEREO] L/R corr={corr:+.3f} | clipped={clipped}")

    for ts in (5.7, 26.7, 40.3, 51.2, 62.2, 75.2, 90.8, 98.6, 106.1, 112.0, 116.0, 125.7):
        run(["ffmpeg", "-y", "-v", "error", "-ss", str(ts), "-i", FINAL_MP4, "-frames:v", "1", os.path.join(QA_DIR, f"mp4_{ts:06.2f}s.png")])
    print(f"Extracted 12 final MP4 spot-check frames -> {QA_DIR}")


if __name__ == "__main__":
    main()
