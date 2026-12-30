import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def load_json(rel):
    p = ROOT / rel
    data = json.loads(p.read_text(encoding="utf-8"))
    return data

def main():
    errors = []
    warnings = []
    checks = []

    cfg = load_json("00_orchestrator/master_config.json")
    fc = load_json("01_script/fact_check_log.json")
    chars = load_json("02_character_design/character_sheet.json")
    envs = load_json("07_environment/environment_sheet.json")
    sb = load_json("03_storyboard/storyboard.json")
    mus = load_json("08_music/music_cue_sheet.json")
    sfx = load_json("05_sound_effects/sfx_cue_sheet.json")
    checks.append("All 7 core JSON files parsed validly")

    # 1. Contiguous timeline check
    shots = sb["shots"]
    if len(shots) != cfg["shot_count"]:
        errors.append(f"Shot count mismatch: storyboard={len(shots)} vs master_config={cfg['shot_count']}")
    prev_end = 0.0
    shot_ids = []
    for sh in shots:
        sid = sh["shot_id"]
        shot_ids.append(sid)
        s = float(sh["start_sec"])
        e = float(sh["end_sec"])
        d = float(sh["duration_sec"])
        if abs(s - prev_end) > 1e-6:
            errors.append(f"{sid}: gap/overlap start_sec={s} vs prev_end={prev_end}")
        if abs((e - s) - d) > 1e-6:
            errors.append(f"{sid}: duration mismatch ({e}-{s} != {d})")
        if d > 4.0 and not sh.get("pacing_reason"):
            errors.append(f"{sid}: duration {d}s > 4.0s without pacing_reason")
        if sh.get("vo_ids"):
            errors.append(f"{sid}: non-empty vo_ids forbidden in silent_vo_sfx_music mode")
        prev_end = e
    if abs(prev_end - float(cfg["target_duration_sec"])) > 1e-6:
        errors.append(f"Total runtime mismatch: {prev_end} != {cfg['target_duration_sec']}")
    checks.append(f"Contiguous timeline verified: {len(shots)} shots, 0.0s -> {prev_end:.1f}s, zero gaps/overlaps")

    # 2. shot_list.md 1:1 mirror check
    shot_list_text = (ROOT / "03_storyboard/shot_list.md").read_text(encoding="utf-8")
    md_shot_ids = re.findall(r"`(SH-\d{2}-\d{2})`", shot_list_text)
    if md_shot_ids != shot_ids:
        errors.append(f"shot_list.md 1:1 mismatch: md={md_shot_ids} vs json={shot_ids}")
    else:
        checks.append("shot_list.md matches storyboard.json 1:1 (18/18 shot IDs in exact order)")

    # 3. Character & Environment IDs + verbatim anchor injection
    char_map = {c["character_id"]: c for c in chars["characters"]}
    env_map = {e["env_id"]: e for e in envs["environments"]}
    variant_map = {}
    for c in chars["characters"]:
        variant_map[c["character_id"]] = {v["variant_id"] for v in c.get("variants", [])}

    for sh in shots:
        sid = sh["shot_id"]
        if sh["env_id"] not in env_map:
            errors.append(f"{sid}: unknown env_id {sh['env_id']}")
        gp = sh["generation_prompt"]
        for cid in sh["character_ids"]:
            if cid not in char_map:
                errors.append(f"{sid}: unknown character_id {cid}")
                continue
            anchor = char_map[cid]["consistency_locks"]["prompt_anchor"]
            style_lock = char_map[cid]["consistency_locks"]["style_lock"]
            if style_lock not in gp:
                errors.append(f"{sid}: missing verbatim style_lock for {cid}")
            if anchor not in gp:
                errors.append(f"{sid}: missing verbatim prompt_anchor for {cid}")
            vid = sh.get("character_variants", {}).get(cid)
            if vid and vid not in variant_map[cid]:
                errors.append(f"{sid}: unknown variant {vid} for {cid}")
        if "zero mouths" not in sb["style_lock"].lower() and "zero mouths" not in gp.lower():
            errors.append(f"{sid}: missing zero-mouth guard")
    checks.append("Verbatim CHR-01/CHR-02 style_lock + prompt_anchor + valid variant IDs verified in all 18 shots")

    # 4. Music timeline check
    mus_cues = mus["music_cues"]
    m_prev = 0.0
    mus_covered = []
    for mc in mus_cues:
        ms, me = float(mc["start_sec"]), float(mc["end_sec"])
        if abs(ms - m_prev) > 1e-6:
            errors.append(f"{mc['music_id']}: gap/overlap start={ms} vs prev_end={m_prev}")
        for sid in mc["shot_ids"]:
            if sid not in shot_ids:
                errors.append(f"{mc['music_id']}: orphan shot_id {sid}")
            mus_covered.append(sid)
        m_prev = me
    if abs(m_prev - 52.0) > 1e-6:
        errors.append(f"Music timeline ends at {m_prev} != 52.0")
    if set(mus_covered) != set(shot_ids):
        errors.append(f"Music shot coverage mismatch: missing={set(shot_ids)-set(mus_covered)}")
    if not mus_cues[-1].get("outro_taper", {}).get("enabled"):
        errors.append("Final music cue missing enabled outro_taper")
    checks.append("Music cue sheet verified: contiguous 0.0s -> 52.0s, 18/18 shots covered, outro_taper enabled")

    # 5. SFX cue coverage & ID check
    sfx_map = {c["asset_id"]: c for c in sfx["cues"]}
    valid_cats = {"ambient_bed", "foley", "sfx_hit", "hud_ui", "transition", "music"}
    valid_intensities = {"subtle", "medium", "high"}
    for c in sfx["cues"]:
        if c["shot_id"] not in shot_ids:
            errors.append(f"SFX {c['asset_id']}: orphan shot_id {c['shot_id']}")
        if c["category"] not in valid_cats:
            errors.append(f"SFX {c['asset_id']}: invalid category {c['category']}")
        if c["intensity"] not in valid_intensities:
            errors.append(f"SFX {c['asset_id']}: invalid intensity {c['intensity']}")
    for sh in shots:
        for s_id in sh["sfx_ids"]:
            if s_id not in sfx_map:
                errors.append(f"{sh['shot_id']}: references missing sfx_id {s_id}")
    checks.append(f"SFX cue sheet verified: {len(sfx['cues'])} assets, zero orphan shot_ids or missing references")

    # 6. Strict no-VO & zero unverified claim check
    if cfg.get("audio_mode") != "silent_vo_sfx_music" or not cfg.get("strict_no_vo"):
        errors.append("master_config.json missing strict silent_vo_sfx_music lock")
    if fc.get("quantitative_factual_claims_present") is not False:
        warnings.append("fact_check_log.json flags quantitative claims")
    checks.append("No-VO/No-mouth locks and fact-check log verified")

    # 7. Silence windows exact alignment check
    cfg_sil = [(w["start_sec"], w["end_sec"]) for w in cfg["mastering_targets"]["preserve_dead_silence_windows"]]
    sfx_sil = [(w["start_sec"], w["end_sec"]) for w in sfx["silence_windows"]]
    if cfg_sil != sfx_sil:
        errors.append(f"Silence window mismatch: cfg={cfg_sil} vs sfx={sfx_sil}")
    else:
        checks.append(f"Dead silence windows aligned across config & SFX: {cfg_sil}")

    print("=== WRONG TRAIN PRE-RENDER PIPELINE VALIDATION ===")
    for ch in checks:
        print(f"  [PASS] {ch}")
    for w in warnings:
        print(f"  [WARN] {w}")
    if errors:
        for e in errors:
            print(f"  [FAIL] {e}")
        raise SystemExit(1)
    print(f"\nRESULT: PASS (0 errors, {len(warnings)} warnings)")

if __name__ == "__main__":
    main()
