param(
    [Parameter(Mandatory = $true)][string]$ShotScript,
    [string]$OutputPath = "",
    [ValidateSet("draft_lowspec", "final_lowspec", "final_gpu")][string]$Profile = "draft_lowspec",
    [switch]$RenderAnimation
)

$ErrorActionPreference = "Stop"

# Locate Blender executable automatically
$blenderExe = $null
$inPath = Get-Command blender -ErrorAction SilentlyContinue
if ($inPath) {
    $blenderExe = $inPath.Source
} else {
    $roots = @(
        "$env:ProgramFiles\Blender Foundation",
        "${env:ProgramFiles(x86)}\Blender Foundation",
        "$env:LOCALAPPDATA\Programs\Blender Foundation",
        "C:\Blender"
    )
    foreach ($r in $roots) {
        if (Test-Path $r) {
            $found = Get-ChildItem -Path $r -Filter "blender.exe" -Recurse -Depth 3 -ErrorAction SilentlyContinue | Select-Object -First 1
            if ($found) { $blenderExe = $found.FullName; break }
        }
    }
}

if (-not $blenderExe) {
    Write-Host "[ERROR] Blender is not installed on this machine." -ForegroundColor Red
    Write-Host "Recommended for Intel HD 4600 / 8 GB RAM: Blender 3.6 LTS (EEVEE Legacy)"
    Write-Host "Download: https://download.blender.org/release/Blender3.6/"
    Write-Host "Or install latest (for stronger GPUs): winget install BlenderFoundation.Blender"
    exit 2
}

$scriptAbs = Resolve-Path $ShotScript
Write-Host "Using Blender : $blenderExe"
Write-Host "Shot Script   : $scriptAbs"
Write-Host "Profile       : $Profile"

$argsList = @("--background", "--python", $scriptAbs.Path, "--", "--profile", $Profile)
if ($OutputPath) { $argsList += @("--output", $OutputPath) }
if ($RenderAnimation) { $argsList += @("--render-anim") }

& $blenderExe @argsList
exit $LASTEXITCODE
