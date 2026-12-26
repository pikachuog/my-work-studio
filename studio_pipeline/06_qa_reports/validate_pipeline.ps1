param(
    [string]$PipelineRoot = (Split-Path -Parent $PSScriptRoot),
    [switch]$WriteReport
)

$ErrorActionPreference = "Stop"
$results = New-Object System.Collections.Generic.List[object]

function Add-Check {
    param(
        [string]$Gate,
        [string]$CheckId,
        [ValidateSet("pass", "warn", "fail")][string]$Status,
        [string]$Message
    )
    $results.Add([pscustomobject]@{
        Gate    = $Gate
        CheckId = $CheckId
        Status  = $Status
        Message = $Message
    })
}

# --- 1. JSON Syntax Check ---
$jsonFiles = Get-ChildItem -Path $PipelineRoot -Recurse -Filter *.json
$parsed = @{}
foreach ($f in $jsonFiles) {
    $rel = $f.FullName.Substring($PipelineRoot.Length).TrimStart('\', '/').Replace('\', '/')
    try {
        $parsed[$rel] = Get-Content $f.FullName -Raw | ConvertFrom-Json
        Add-Check "Schema" "JSON" "pass" "Valid JSON: $rel"
    } catch {
        Add-Check "Schema" "JSON" "fail" "Invalid JSON in $rel : $($_.Exception.Message)"
    }
}

# --- 2. Gate 0: master_config.json paths & pipeline_order ---
$cfg = $parsed["00_orchestrator/master_config.json"]
if ($cfg) {
    $missing = @()
    foreach ($p in $cfg.paths.PSObject.Properties) {
        $full = Join-Path $PipelineRoot $p.Value
        if (-not (Test-Path $full)) { $missing += "$($p.Name) -> $($p.Value)" }
    }
    if ($missing.Count -eq 0) {
        Add-Check "Gate 0" "QA-00-PATHS" "pass" "All $(@($cfg.paths.PSObject.Properties).Count) master_config paths exist"
    } else {
        Add-Check "Gate 0" "QA-00-PATHS" "fail" "Missing paths: $($missing -join '; ')"
    }

    $expectedOrder = @(
        "01_script","02_character_design","07_environment","03_storyboard",
        "04_voiceover","08_music","05_sound_effects","09_video_generation",
        "10_lipsync_vfx_cleanup","11_editor_assembly","06_qa_reports"
    )
    $actualOrder = @($cfg.pipeline_order)
    if (($actualOrder -join ",") -eq ($expectedOrder -join ",")) {
        Add-Check "Gate 0" "QA-00-ORDER" "pass" "Pipeline order matches exact 11-stage spec"
    } else {
        Add-Check "Gate 0" "QA-00-ORDER" "fail" "Pipeline order mismatch: $($actualOrder -join ' -> ')"
    }

    if ($cfg.governance.qa_approves_every_stage_before_next -eq $true) {
        Add-Check "Gate 0" "QA-00-GOV" "pass" "Per-stage QA approval lock enabled"
    } else {
        Add-Check "Gate 0" "QA-00-GOV" "fail" "qa_approves_every_stage_before_next must be true"
    }
}

# --- 3. Stage 1: fact_check_log.json ---
$fc = $parsed["01_script/fact_check_log.json"]
if ($fc) {
    $unverified = @($fc.claims | Where-Object { $_.status -ne "verified" })
    if ($unverified.Count -eq 0) {
        Add-Check "Stage 1" "QA-01-FC" "pass" "All $($fc.claims.Count) claim(s) verified"
    } else {
        Add-Check "Stage 1" "QA-01-FC" "warn" "$($unverified.Count) claim(s) still pending/needs_revision in fact_check_log.json"
    }
}

# --- 4. Stage 2: character_sheet.json ---
$cs = $parsed["02_character_design/character_sheet.json"]
$validChars = @()
if ($cs) {
    $validChars = @($cs.characters | ForEach-Object { $_.character_id })
    $dupChars = @($validChars | Group-Object | Where-Object { $_.Count -gt 1 })
    if ($dupChars.Count -gt 0) {
        Add-Check "Stage 2" "QA-02-UNIQ" "fail" "Duplicate character_id: $($dupChars.Name -join ', ')"
    } else {
        Add-Check "Stage 2" "QA-02-UNIQ" "pass" "$($validChars.Count) unique character_id(s)"
    }
    $emptyAnchors = @($cs.characters | Where-Object { [string]::IsNullOrWhiteSpace($_.consistency_locks.prompt_anchor) })
    if ($emptyAnchors.Count -gt 0) {
        Add-Check "Stage 2" "QA-02-ANCHOR" "warn" "Empty prompt_anchor for: $($emptyAnchors.character_id -join ', ')"
    } else {
        Add-Check "Stage 2" "QA-02-ANCHOR" "pass" "All characters have populated prompt_anchor"
    }
}

# --- 5. Stage 3: environment_sheet.json ---
$envSheet = $parsed["07_environment/environment_sheet.json"]
$validEnvs = @()
if ($envSheet) {
    $validEnvs = @($envSheet.environments | ForEach-Object { $_.env_id })
    $dupEnvs = @($validEnvs | Group-Object | Where-Object { $_.Count -gt 1 })
    if ($dupEnvs.Count -gt 0) {
        Add-Check "Stage 3" "QA-ENV-UNIQ" "fail" "Duplicate env_id: $($dupEnvs.Name -join ', ')"
    } else {
        Add-Check "Stage 3" "QA-ENV-UNIQ" "pass" "$($validEnvs.Count) unique env_id(s)"
    }
}

# --- 6. Stage 4: storyboard.json ---
$sb = $parsed["03_storyboard/storyboard.json"]
$validShots = @()
if ($sb) {
    $validShots = @($sb.shots | ForEach-Object { $_.shot_id })
    $dupShots = @($validShots | Group-Object | Where-Object { $_.Count -gt 1 })
    if ($dupShots.Count -gt 0) {
        Add-Check "Stage 4" "QA-03-UNIQ" "fail" "Duplicate shot_id: $($dupShots.Name -join ', ')"
    } else {
        Add-Check "Stage 4" "QA-03-UNIQ" "pass" "$($validShots.Count) unique shot_id(s)"
    }

    $ordered = @($sb.shots | Sort-Object order)
    $gapErrors = @()
    for ($i = 0; $i -lt $ordered.Count; $i++) {
        $sh = $ordered[$i]
        $calcDur = [math]::Round(($sh.end_sec - $sh.start_sec), 3)
        if ([math]::Abs($calcDur - $sh.duration_sec) -gt 0.01) {
            $gapErrors += "$($sh.shot_id) duration mismatch ($($sh.duration_sec) vs $calcDur)"
        }
        if ($i -gt 0) {
            $prev = $ordered[$i - 1]
            if ([math]::Abs($sh.start_sec - $prev.end_sec) -gt 0.01) {
                $gapErrors += "Gap/overlap between $($prev.shot_id) and $($sh.shot_id)"
            }
        }
    }
    if ($gapErrors.Count -eq 0) {
        Add-Check "Stage 4" "QA-03-CONTIG" "pass" "Storyboard timeline is contiguous (zero gaps/overlaps)"
    } else {
        Add-Check "Stage 4" "QA-03-CONTIG" "fail" ($gapErrors -join '; ')
    }

    $orphanChars = @($sb.shots | ForEach-Object { $_.character_ids } | Where-Object { $_ -and ($validChars -notcontains $_) })
    $orphanEnvs  = @($sb.shots | ForEach-Object { $_.env_ids }       | Where-Object { $_ -and ($validEnvs -notcontains $_) })
    if ($orphanChars.Count -eq 0 -and $orphanEnvs.Count -eq 0) {
        Add-Check "Stage 4" "QA-03-REFS" "pass" "Zero orphaned character_ids or env_ids in storyboard.json"
    } else {
        Add-Check "Stage 4" "QA-03-REFS" "fail" "Orphans: chars=$($orphanChars -join ',') envs=$($orphanEnvs -join ',')"
    }
}

# --- 7. Stage 5: vo_manifest.json ---
$vo = $parsed["04_voiceover/vo_manifest.json"]
if ($vo) {
    $badVoShot = @($vo.lines | Where-Object { $validShots -notcontains $_.shot_id })
    $badVoChar = @($vo.lines | Where-Object { $validChars -notcontains $_.character_id })
    if ($badVoShot.Count -eq 0 -and $badVoChar.Count -eq 0) {
        Add-Check "Stage 5" "QA-04-LINKS" "pass" "Zero orphaned vo_id references ($($vo.lines.Count) line(s))"
    } else {
        Add-Check "Stage 5" "QA-04-LINKS" "fail" "Orphaned VO links: shots=$($badVoShot.vo_id -join ',') chars=$($badVoChar.vo_id -join ',')"
    }
    $leakyTags = @($vo.lines | Where-Object { $_.tts_clean_text -match '\[.*?\]|\{.*?\}|\*.*?\*' })
    if ($leakyTags.Count -eq 0) {
        Add-Check "Stage 5" "QA-04-CLEAN" "pass" "tts_clean_text contains zero stray inline tags"
    } else {
        Add-Check "Stage 5" "QA-04-CLEAN" "fail" "Stray tags in tts_clean_text: $($leakyTags.vo_id -join ', ')"
    }
}

# --- 8. Stage 6: music_cue_sheet.json ---
$mus = $parsed["08_music/music_cue_sheet.json"]
if ($mus) {
    $orphanMus = @($mus.cues | Where-Object { $validShots -notcontains $_.shot_id })
    if ($orphanMus.Count -eq 0) {
        Add-Check "Stage 6" "QA-MUS-ORPHAN" "pass" "Zero orphaned music cues ($($mus.cues.Count) cue(s))"
    } else {
        Add-Check "Stage 6" "QA-MUS-ORPHAN" "fail" "Orphaned music cues: $($orphanMus.music_id -join ', ')"
    }
    $taperOk = @($mus.cues | Where-Object { $_.outro_taper.enabled -eq $true -and $_.outro_taper.fade_duration_ms -gt 0 })
    if ($mus.cues.Count -eq 0 -or $taperOk.Count -gt 0) {
        Add-Check "Stage 6" "QA-MUS-TAPER" "pass" "Music outro taper explicitly configured"
    } else {
        Add-Check "Stage 6" "QA-MUS-TAPER" "fail" "Missing explicit outro_taper in music_cue_sheet.json"
    }
}

# --- 9. Stage 7: sfx_cue_sheet.json ---
$sfx = $parsed["05_sound_effects/sfx_cue_sheet.json"]
if ($sfx) {
    $allowedStereo = @("mono_center", "light_stereo", "wide_stereo")
    $allowedCat    = @("ambient_bed", "foley", "sfx_hit", "hud_ui", "transition", "music")
    $allowedInt    = @("subtle", "medium", "high")
    $beds  = @($sfx.layer_1_ambient_beds)
    $hits  = @($sfx.layer_2_sfx_and_foley)
    $music = @($sfx.layer_3_music)
    $allCues = $beds + $hits + $music

    $orphanShots = @($allCues | Where-Object { $validShots -notcontains $_.shot_id })
    if ($orphanShots.Count -eq 0) {
        Add-Check "Stage 7" "QA-05-ORPHAN" "pass" "Zero orphaned SFX cues ($($allCues.Count) cue(s))"
    } else {
        Add-Check "Stage 7" "QA-05-ORPHAN" "fail" "Orphaned cues: $($orphanShots.asset_id -join ', ')"
    }
    if ($beds.Count -gt 0) {
        Add-Check "Stage 7" "QA-05-BED" "pass" "Layer 1 ambient bed present ($($beds.Count) bed(s))"
    } else {
        Add-Check "Stage 7" "QA-05-BED" "fail" "Missing mandatory Layer 1 ambient bed"
    }
    $enumErrors = @()
    foreach ($c in $allCues) {
        if ($allowedStereo -notcontains $c.stereo_placement) { $enumErrors += "$($c.asset_id):stereo=$($c.stereo_placement)" }
        if ($allowedCat -notcontains $c.category)            { $enumErrors += "$($c.asset_id):cat=$($c.category)" }
        if ($allowedInt -notcontains $c.intensity)           { $enumErrors += "$($c.asset_id):int=$($c.intensity)" }
    }
    if ($enumErrors.Count -eq 0) {
        Add-Check "Stage 7" "QA-05-ENUMS" "pass" "All SFX metadata enums strictly valid"
    } else {
        Add-Check "Stage 7" "QA-05-ENUMS" "fail" "Invalid enums: $($enumErrors -join ', ')"
    }
}

# --- 10. Stage 8: video_gen_manifest.json ---
$vg = $parsed["09_video_generation/video_gen_manifest.json"]
if ($vg) {
    $vgShots = @($vg.clips | ForEach-Object { $_.shot_id })
    $missingVg = @($validShots | Where-Object { $vgShots -notcontains $_ })
    $orphanVg  = @($vgShots    | Where-Object { $validShots -notcontains $_ })
    if ($missingVg.Count -eq 0 -and $orphanVg.Count -eq 0) {
        Add-Check "Stage 8" "QA-VID-SYNC" "pass" "video_gen_manifest synced 1:1 with storyboard ($($vgShots.Count) clip(s))"
    } else {
        Add-Check "Stage 8" "QA-VID-SYNC" "fail" "Mismatch: missing=$($missingVg -join ',') orphan=$($orphanVg -join ',')"
    }
}

# --- 11. Stage 9: cleanup_manifest.json ---
$cln = $parsed["10_lipsync_vfx_cleanup/cleanup_manifest.json"]
if ($cln -and $vg) {
    $vgShots  = @($vg.clips | ForEach-Object { $_.shot_id })
    $clnShots = @($cln.items | ForEach-Object { $_.shot_id })
    $missingCln = @($vgShots | Where-Object { $clnShots -notcontains $_ })
    if ($missingCln.Count -eq 0) {
        Add-Check "Stage 9" "QA-CLN-SYNC" "pass" "cleanup_manifest covers all $($clnShots.Count) generated clip(s)"
    } else {
        Add-Check "Stage 9" "QA-CLN-SYNC" "fail" "Missing cleanup entries: $($missingCln -join ', ')"
    }
}

# --- 12. Stage 10: assembly_timeline.json ---
$edt = $parsed["11_editor_assembly/assembly_timeline.json"]
if ($edt) {
    $edtShots = @($edt.tracks.video_primary | ForEach-Object { $_.shot_id })
    $missingEdt = @($validShots | Where-Object { $edtShots -notcontains $_ })
    if ($missingEdt.Count -eq 0) {
        Add-Check "Stage 10" "QA-EDT-SYNC" "pass" "assembly_timeline covers all $($edtShots.Count) storyboard shot(s)"
    } else {
        Add-Check "Stage 10" "QA-EDT-SYNC" "fail" "Missing shots on assembly timeline: $($missingEdt -join ', ')"
    }
}

# --- 13. Consistency Checkpoints (CHK-01, CHK-02, CHK-03) ---
$chkLog = $parsed["12_consistency_librarian/consistency_audit_log.json"]
$chkMap = @{}
if ($chkLog) {
    $expectedChk = @("CHK-01:02_character_design", "CHK-02:03_storyboard", "CHK-03:09_video_generation")
    $actualChk   = @($chkLog.checkpoints | ForEach-Object { "$($_.checkpoint_id):$($_.after_stage)" })
    foreach ($c in $chkLog.checkpoints) { $chkMap[$c.checkpoint_id] = $c.status }
    if (($actualChk -join ",") -eq ($expectedChk -join ",")) {
        Add-Check "Consistency" "QA-CHK-MAP" "pass" "All 3 consistency checkpoints registered (post-Char, post-Storyboard, post-VideoGen)"
    } else {
        Add-Check "Consistency" "QA-CHK-MAP" "fail" "Checkpoint mismatch: $($actualChk -join ', ')"
    }
    $pendingChk = @($chkLog.checkpoints | Where-Object { $_.status -ne "pass" })
    if ($pendingChk.Count -gt 0) {
        Add-Check "Consistency" "QA-CHK-STAT" "warn" "$($pendingChk.Count) consistency checkpoint(s) pending: $($pendingChk.checkpoint_id -join ', ')"
    } else {
        Add-Check "Consistency" "QA-CHK-STAT" "pass" "All 3 consistency checkpoints passed"
    }
}

# --- 14. Strict Sequential QA Approval Enforcement ---
$qaLog = $parsed["06_qa_reports/qa_log.json"]
if ($qaLog -and $cfg) {
    $seq = @("00_orchestrator") + @($cfg.pipeline_order) + @("assets_final")
    $qaMap = @{}
    foreach ($s in $qaLog.stages) { $qaMap[$s.stage] = $s }

    $gateViolations = @()
    $blocked = $false
    $blockingStage = ""
    foreach ($st in $seq) {
        $entry = $qaMap[$st]
        if (-not $entry) {
            $gateViolations += "Missing stage in qa_log.json: $st"
            continue
        }
        $status = $entry.status
        $isApproved = $status -in @("pass", "pass_with_notes")
        $isStarted  = $status -in @("in_progress", "pass", "pass_with_notes", "fail")

        if ($blocked -and $isStarted) {
            $gateViolations += "Stage '$st' ($status) started/advanced before '$blockingStage' was approved by QA Director"
        }
        if ($isApproved -and $entry.consistency_checkpoint) {
            $cid = $entry.consistency_checkpoint
            if (-not $chkMap.ContainsKey($cid) -or $chkMap[$cid] -ne "pass") {
                $gateViolations += "Stage '$st' approved while required consistency checkpoint '$cid' is not 'pass'"
            }
        }
        if (-not $blocked -and -not $isApproved) {
            $blocked = $true
            $blockingStage = $st
        }
    }
    if ($gateViolations.Count -eq 0) {
        Add-Check "Governance" "QA-SEQ-LOCK" "pass" "Sequential per-stage QA approval lock respected"
    } else {
        Add-Check "Governance" "QA-SEQ-LOCK" "fail" ($gateViolations -join '; ')
    }
}

# --- Output Summary ---
$fails  = @($results | Where-Object { $_.Status -eq "fail" })
$warns  = @($results | Where-Object { $_.Status -eq "warn" })
$passes = @($results | Where-Object { $_.Status -eq "pass" })

foreach ($r in $results) {
    $tag = $r.Status.ToUpper().PadRight(4)
    Write-Host "[$tag] [$($r.Gate)] $($r.CheckId): $($r.Message)"
}
Write-Host ""
Write-Host "SUMMARY: $($passes.Count) pass, $($warns.Count) warn, $($fails.Count) fail"

if ($WriteReport) {
    $stamp = Get-Date -Format "yyyyMMdd_HHmmss"
    $reportPath = Join-Path $PSScriptRoot "qa_report_$stamp.json"
    [pscustomobject]@{
        generated_at  = (Get-Date).ToUniversalTime().ToString("o")
        pipeline_root = $PipelineRoot
        summary       = [pscustomobject]@{ pass = $passes.Count; warn = $warns.Count; fail = $fails.Count }
        checks        = $results
    } | ConvertTo-Json -Depth 6 | Set-Content -Path $reportPath -Encoding UTF8
    Write-Host "REPORT SAVED: $reportPath"
}

if ($fails.Count -gt 0) { exit 1 } else { exit 0 }
