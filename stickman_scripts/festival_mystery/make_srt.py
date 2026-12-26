import json, os
base = os.path.dirname(os.path.abspath(__file__))
m = json.load(open(os.path.join(base, "vo", "manifest.json"), encoding="utf-8"))
def fmt(t):
    ms = int(round((t - int(t)) * 1000)) % 1000
    s = int(t) % 60
    mn = (int(t) // 60) % 60
    hr = int(t) // 3600
    return f"{hr:02d}:{mn:02d}:{s:02d},{ms:03d}"
out = []
for i, seg in enumerate(m["segments"], 1):
    txt = seg["text"].replace("\n\n", " ").replace("\n", " ").strip()
    out.append(f"{i}\n{fmt(seg['start'])} --> {fmt(seg['end'])}\n{txt}\n")
p = os.path.join(base, "out", "festival_captions.srt")
open(p, "w", encoding="utf-8").write("\n".join(out))
print("Saved SRT:", p, f"({len(out)} cues)")
