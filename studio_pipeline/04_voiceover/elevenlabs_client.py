"""
Reusable ElevenLabs API Connector for Antigravity Mini Automation Studio
- Reads ELEVENLABS_API_KEY safely from environment or studio_pipeline/.env
- Zero mandatory third-party SDK dependencies (uses Python stdlib urllib)
- Supports:
    python elevenlabs_client.py check         -> verify key & subscription status
    python elevenlabs_client.py voices        -> list available voices & IDs
    python elevenlabs_client.py tts ...       -> generate speech + word timestamps
    python elevenlabs_client.py sfx ...       -> generate custom SFX audio
"""
import argparse
import base64
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

BASE_URL = "https://api.elevenlabs.io/v1"
STUDIO_ROOT = Path(__file__).resolve().parent.parent
ENV_CANDIDATES = [STUDIO_ROOT / ".env", STUDIO_ROOT.parent / ".env"]


def load_env_file():
    for env_path in ENV_CANDIDATES:
        if not env_path.exists():
            continue
        for raw in env_path.read_text(encoding="utf-8-sig").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k = k.strip()
            v = v.strip().strip('"').strip("'")
            if k and k not in os.environ and v and v != "your_elevenlabs_api_key_here":
                os.environ[k] = v


def get_api_key() -> str:
    load_env_file()
    key = os.environ.get("ELEVENLABS_API_KEY") or os.environ.get("ELEVEN_API_KEY") or ""
    if not key:
        raise RuntimeError(
            "ELEVENLABS_API_KEY not found. Set it as a Windows User environment variable "
            "or place it in studio_pipeline/.env (see studio_pipeline/.env.example)."
        )
    return key


def api_request(method: str, endpoint: str, payload: dict = None, accept: str = "application/json") -> bytes:
    key = get_api_key()
    url = f"{BASE_URL}{endpoint}"
    headers = {
        "xi-api-key": key,
        "Accept": accept,
    }
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.read()
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"ElevenLabs API HTTP {exc.code} on {endpoint}: {body[:400]}") from exc


def cmd_check():
    try:
        raw = api_request("GET", "/user")
        info = json.loads(raw.decode("utf-8"))
        sub = info.get("subscription", {})
        print(json.dumps({
            "status": "connected",
            "auth_check": "/user",
            "tier": sub.get("tier"),
            "character_count": sub.get("character_count"),
            "character_limit": sub.get("character_limit"),
            "can_use_instant_voice_cloning": sub.get("can_use_instant_voice_cloning"),
        }, indent=2))
    except RuntimeError as exc:
        if "missing_permissions" not in str(exc) and "user_read" not in str(exc):
            raise
        # Key is valid but scoped without user_read; verify connectivity via /voices
        vraw = api_request("GET", "/voices")
        voices = json.loads(vraw.decode("utf-8")).get("voices", [])
        print(json.dumps({
            "status": "connected",
            "auth_check": "/voices (user_read permission not enabled)",
            "default_voice_id": os.environ.get("ELEVENLABS_VOICE_ID", ""),
            "default_model_id": os.environ.get("ELEVENLABS_MODEL_ID", "eleven_multilingual_v2"),
            "voice_count": len(voices),
        }, indent=2))


def cmd_voices():
    raw = api_request("GET", "/voices")
    data = json.loads(raw.decode("utf-8"))
    voices = data.get("voices", [])
    print(f"Found {len(voices)} voice(s):")
    for v in voices:
        labels = v.get("labels") or {}
        desc = ", ".join(f"{k}={val}" for k, val in list(labels.items())[:4])
        print(f"  {v.get('voice_id')}  |  {v.get('name')}  ({v.get('category', 'unknown')})  [{desc}]")


def chars_to_words(alignment: dict):
    chars = alignment.get("characters", [])
    starts = alignment.get("character_start_times_seconds", [])
    ends = alignment.get("character_end_times_seconds", [])
    words = []
    cur = []
    w_start = None
    w_end = None
    for ch, s, e in zip(chars, starts, ends):
        if ch.isspace():
            if cur:
                words.append({"word": "".join(cur), "start": round(w_start, 3), "end": round(w_end, 3)})
                cur, w_start, w_end = [], None, None
        else:
            if w_start is None:
                w_start = s
            w_end = e
            cur.append(ch)
    if cur:
        words.append({"word": "".join(cur), "start": round(w_start, 3), "end": round(w_end, 3)})
    return words


def cmd_tts(args):
    model_id = args.model or os.environ.get("ELEVENLABS_MODEL_ID", "eleven_multilingual_v2")
    payload = {
        "text": args.text,
        "model_id": model_id,
        "voice_settings": {
            "stability": args.stability,
            "similarity_boost": args.similarity,
            "style": args.style,
            "use_speaker_boost": True,
        },
    }
    raw = api_request("POST", f"/text-to-speech/{args.voice_id}/with-timestamps", payload=payload)
    data = json.loads(raw.decode("utf-8"))
    out_mp3 = Path(args.out)
    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    out_mp3.write_bytes(base64.b64decode(data["audio_base64"]))
    words = chars_to_words(data.get("alignment") or {})
    if args.timings_out:
        Path(args.timings_out).write_text(json.dumps(words, indent=2), encoding="utf-8")
    print(f"SAVED AUDIO: {out_mp3} ({out_mp3.stat().st_size} bytes) | {len(words)} synced words")


def cmd_sfx(args):
    payload = {
        "text": args.prompt,
        "duration_seconds": args.duration,
        "prompt_influence": args.influence,
    }
    raw = api_request("POST", "/sound-generation", payload=payload, accept="audio/mpeg")
    out_mp3 = Path(args.out)
    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    out_mp3.write_bytes(raw)
    print(f"SAVED SFX: {out_mp3} ({len(raw)} bytes)")


def main():
    ap = argparse.ArgumentParser(description="ElevenLabs connector for Antigravity Studio")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    sub.add_parser("voices")

    p_tts = sub.add_parser("tts")
    p_tts.add_argument("--voice-id", required=True)
    p_tts.add_argument("--text", required=True)
    p_tts.add_argument("--out", required=True)
    p_tts.add_argument("--timings-out", default="")
    p_tts.add_argument("--model", default="")
    p_tts.add_argument("--stability", type=float, default=0.45)
    p_tts.add_argument("--similarity", type=float, default=0.80)
    p_tts.add_argument("--style", type=float, default=0.25)

    p_sfx = sub.add_parser("sfx")
    p_sfx.add_argument("--prompt", required=True)
    p_sfx.add_argument("--out", required=True)
    p_sfx.add_argument("--duration", type=float, default=2.0)
    p_sfx.add_argument("--influence", type=float, default=0.4)

    args = ap.parse_args()
    try:
        if args.cmd == "check":
            cmd_check()
        elif args.cmd == "voices":
            cmd_voices()
        elif args.cmd == "tts":
            cmd_tts(args)
        elif args.cmd == "sfx":
            cmd_sfx(args)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
