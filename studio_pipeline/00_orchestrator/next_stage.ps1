param(
    [string]$PipelineRoot = (Split-Path -Parent $PSScriptRoot)
)

$ErrorActionPreference = "Stop"

$cfgPath = Join-Path $PipelineRoot "00_orchestrator/master_config.json"
$qaPath  = Join-Path $PipelineRoot "06_qa_reports/qa_log.json"
$chkPath = Join-Path $PipelineRoot "12_consistency_librarian/consistency_audit_log.json"

$cfg = Get-Content $cfgPath -Raw | ConvertFrom-Json
$qa  = Get-Content $qaPath  -Raw | ConvertFrom-Json
$chk = Get-Content $chkPath -Raw | ConvertFrom-Json

$qaMap = @{}
foreach ($s in $qa.stages) { $qaMap[$s.stage] = $s }

$chkMap = @{}
foreach ($c in $chk.checkpoints) { $chkMap[$c.checkpoint_id] = $c }

$agentByStage = @{}
foreach ($p in $cfg.agents.PSObject.Properties) {
    $agentByStage[$p.Value.stage] = [pscustomobject]@{
        Name   = $p.Name
        Prompt = $p.Value.prompt
        Chk    = $p.Value.consistency_checkpoint
    }
}

$fullOrder = @("00_orchestrator") + @($cfg.pipeline_order) + @("assets_final")

Write-Host "=== ANTIGRAVITY MINI AUTOMATION STUDIO ==="
Write-Host "Project: $($cfg.project_id) | Assembly: $($cfg.assembly_target)"
Write-Host ""

$nextAction = $null
for ($i = 0; $i -lt $fullOrder.Count; $i++) {
    $stage = $fullOrder[$i]
    $entry = $qaMap[$stage]
    $status = if ($entry) { $entry.status } else { "missing" }
    $chkId = if ($entry) { $entry.consistency_checkpoint } else { $null }
    $chkStatus = if ($chkId -and $chkMap.ContainsKey($chkId)) { $chkMap[$chkId].status } else { "-" }
    $agentName = if ($agentByStage.ContainsKey($stage)) { $agentByStage[$stage].Name } else { "qa_director_agent" }

    $badge = switch ($status) {
        "pass"            { "[PASS]" }
        "pass_with_notes" { "[PASS*]" }
        "fail"            { "[FAIL]" }
        "in_progress"     { "[RUN ]" }
        default           { "[WAIT]" }
    }

    $chkLabel = if ($chkId) { " | ${chkId}: $chkStatus" } else { "" }
    Write-Host ("{0,2}. {1,-7} {2,-24} ({3}){4}" -f $i, $badge, $stage, $agentName, $chkLabel)

    if (-not $nextAction -and $status -notin @("pass", "pass_with_notes")) {
        if ($chkId -and $chkStatus -ne "pass") {
            $nextAction = [pscustomobject]@{
                Type   = "CONSISTENCY CHECKPOINT"
                Stage  = $stage
                Agent  = "consistency_agent"
                Prompt = "12_consistency_librarian/consistency_agent_prompt.md"
                Reason = "Run $chkId (currently '$chkStatus') before QA Director can approve '$stage'."
            }
        } elseif ($status -eq "fail") {
            $nextAction = [pscustomobject]@{
                Type   = "FIX BLOCKERS"
                Stage  = $stage
                Agent  = $agentName
                Prompt = if ($agentByStage.ContainsKey($stage)) { $agentByStage[$stage].Prompt } else { "06_qa_reports/qa_director_agent_prompt.md" }
                Reason = "Stage '$stage' failed QA. Resolve blockers and re-submit to qa_director_agent."
            }
        } else {
            $nextAction = [pscustomobject]@{
                Type   = "NEXT STAGE"
                Stage  = $stage
                Agent  = $agentName
                Prompt = if ($agentByStage.ContainsKey($stage)) { $agentByStage[$stage].Prompt } else { "06_qa_reports/qa_director_agent_prompt.md" }
                Reason = "Execute '$stage', then submit to qa_director_agent for approval before advancing."
            }
        }
    }
}

Write-Host ""
if ($nextAction) {
    Write-Host ">>> $($nextAction.Type): $($nextAction.Agent) ($($nextAction.Stage))"
    Write-Host "    Prompt: $($nextAction.Prompt)"
    Write-Host "    Action: $($nextAction.Reason)"
} else {
    Write-Host ">>> COMPLETE: All stages passed and approved for release in assets_final/."
}
