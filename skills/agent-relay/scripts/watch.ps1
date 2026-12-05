param(
    [string]$Conv = "current",
    [int]$IntervalSec = 2,
    [switch]$Once
)

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

$ScriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$RelayPy = Join-Path $ScriptRoot "relay.py"
$UiBat = Join-Path (Split-Path -Parent $ScriptRoot) "ui\AgentRelay.bat"
$StoreRoot = Join-Path $env:USERPROFILE ".agent-relay"
$SessionsDir = Join-Path $StoreRoot "sessions"
$CurrentFile = Join-Path $StoreRoot "current.json"

function Get-DoctorJson {
    $raw = python $RelayPy doctor --json 2>$null
    if ($raw) { try { return ($raw | ConvertFrom-Json) } catch { return $null } }
    return $null
}

function Get-ConvList {
    if (-not (Test-Path $SessionsDir)) { return @() }
    return @(Get-ChildItem $SessionsDir -Filter "conv-*.json" -File | Sort-Object LastWriteTime -Descending)
}

function Resolve-ConvFile {
    param([string]$TargetId)
    if ($TargetId -and $TargetId -ne "current") {
        $p = Join-Path $SessionsDir "$TargetId.json"
        if (Test-Path $p) { return $p }
    }
    if (Test-Path $CurrentFile) {
        try {
            $cid = (Get-Content $CurrentFile -Raw -Encoding UTF8 | ConvertFrom-Json).current_id
            if ($cid) {
                $p = Join-Path $SessionsDir "$cid.json"
                if (Test-Path $p) { return $p }
            }
        } catch {}
    }
    $list = Get-ConvList
    if ($list.Count -gt 0) { return $list[0].FullName }
    return $null
}

function Render-Snapshot {
    param($Doc, [string]$ActiveConvId)
    $convPath = Resolve-ConvFile -TargetId $ActiveConvId
    $conv = $null
    $livePath = $null
    if ($convPath) {
        try {
            $conv = Get-Content $convPath -Raw -Encoding UTF8 | ConvertFrom-Json
            $livePath = Join-Path $SessionsDir "$($conv.id).live.log"
        } catch { $conv = $null }
    }

    if (-not $Once) { Clear-Host }
    $now = Get-Date -Format "HH:mm:ss dd/MM/yyyy"
    $totalConvs = (Get-ConvList).Count
    Write-Host ("=" * 98) -ForegroundColor DarkGray
    Write-Host "  /AI CONVERSATION MONITOR (PowerShell)  |  $now  |  Tong hoi thoai /AI: $totalConvs" -ForegroundColor White
    if ($conv) {
        Write-Host "  Hoi thoai: $($conv.title)  ($($conv.id))" -ForegroundColor Yellow
        Write-Host "  Thu muc:   $($conv.cwd)" -ForegroundColor Gray
    } else {
        Write-Host "  Chua co cuoc hoi thoai /AI nao. Hay go /AI trong Antigravity App hoac Codex App." -ForegroundColor DarkYellow
    }
    Write-Host ("=" * 98) -ForegroundColor DarkGray

    # Panel 1: ANTIGRAVITY
    $agRole = if ($conv) { if ($conv.orchestrator -eq "antigravity") { "[* NHAC TRUONG]" } else { "[NGUOI LAM]" } } else { "[--]" }
    $agRun = if ($conv -and $conv.active_run -and $conv.active_run.running -and $conv.active_run.agent -eq "antigravity") { " << DANG LAM" } else { "" }
    Write-Host ""
    Write-Host "  [1] ANTIGRAVITY  $agRole$agRun" -ForegroundColor Cyan
    if ($Doc -and $Doc.antigravity) {
        $ag = $Doc.antigravity
        $agTok = if ($conv -and $conv.usage -and $conv.usage.antigravity) { "$($conv.usage.antigravity.calls) luot / $($conv.usage.antigravity.total_tokens) tok" } else { "0 luot" }
        Write-Host "      CLI: agy $($ag.version)  |  Model: $($ag.model)  |  Hoi thoai: $agTok" -ForegroundColor Gray
    }
    if ($conv -and $conv.events) {
        $agEv = @($conv.events | Where-Object { $_.agent -eq "antigravity" -or $_.to -eq "antigravity" -or $_.kind -eq "user_prompt" } | Select-Object -Last 4)
        foreach ($e in $agEv) {
            $t = ($e.ts -replace '^\d{4}-\d{2}-\d{2}\s+','')
            $preview = (($e.text -replace '\r?\n',' ') -replace '\s+',' ').Trim()
            if ($preview.Length -gt 84) { $preview = $preview.Substring(0, 84) + "..." }
            Write-Host "      [$t] ($($e.agent)/$($e.kind)): $preview" -ForegroundColor White
        }
    }

    # Panel 2: CODEX
    $cxRole = if ($conv) { if ($conv.orchestrator -eq "codex") { "[* NHAC TRUONG]" } else { "[NGUOI LAM]" } } else { "[--]" }
    $cxRun = if ($conv -and $conv.active_run -and $conv.active_run.running -and $conv.active_run.agent -eq "codex") { " << DANG LAM" } else { "" }
    Write-Host ""
    Write-Host "  [2] CODEX        $cxRole$cxRun" -ForegroundColor Green
    if ($Doc -and $Doc.codex) {
        $cx = $Doc.codex
        $q5 = if ($cx.quota_5h) { "$($cx.quota_5h.used_percent)% (reset $($cx.quota_5h.resets_at))" } else { "N/A" }
        $q7 = if ($cx.quota_7d) { "$($cx.quota_7d.used_percent)% (reset $($cx.quota_7d.resets_at))" } else { "N/A" }
        $cxTok = if ($conv -and $conv.usage -and $conv.usage.codex) { "$($conv.usage.codex.calls) luot / $($conv.usage.codex.total_tokens) tok" } else { "0 luot" }
        Write-Host "      CLI: $($cx.version) [$($cx.plan_type)]  |  Model: $($cx.model) ($($cx.effort))  |  Hoi thoai: $cxTok" -ForegroundColor Gray
        Write-Host "      Han muc 5h: $q5  |  Han muc 7d: $q7" -ForegroundColor DarkGreen
    }
    if ($conv -and $conv.events) {
        $cxEv = @($conv.events | Where-Object { $_.agent -eq "codex" -or $_.to -eq "codex" -or $_.kind -eq "user_prompt" } | Select-Object -Last 4)
        foreach ($e in $cxEv) {
            $t = ($e.ts -replace '^\d{4}-\d{2}-\d{2}\s+','')
            $meta = if ($e.duration_s) { " $($e.duration_s)s" } else { "" }
            if ($e.tokens -and $e.tokens.total) { $meta += " $($e.tokens.total)tok" }
            $preview = (($e.text -replace '\r?\n',' ') -replace '\s+',' ').Trim()
            if ($preview.Length -gt 80) { $preview = $preview.Substring(0, 80) + "..." }
            Write-Host "      [$t] ($($e.agent)/$($e.kind)$meta): $preview" -ForegroundColor White
        }
    }

    if ($livePath -and (Test-Path $livePath)) {
        Write-Host ""
        Write-Host ("-" * 98) -ForegroundColor DarkGray
        Write-Host "  LIVE STREAM (5 dong cuoi):" -ForegroundColor DarkCyan
        Get-Content $livePath -Tail 5 -Encoding UTF8 | ForEach-Object { Write-Host "  $_" -ForegroundColor DarkGray }
    }

    Write-Host ""
    Write-Host ("=" * 98) -ForegroundColor DarkGray
    if (-not $Once) {
        Write-Host "  Phim tat: [N] Hoi thoai ke  |  [L] Moi nhat  |  [S] Doi vai  |  [R] Quota  |  [W] Web UI  |  [Q] Thoat" -ForegroundColor Yellow
    }
}

$docCache = Get-DoctorJson
$lastDocTs = Get-Date
$watchId = $Conv

if ($Once) {
    Render-Snapshot -Doc $docCache -ActiveConvId $watchId
    exit 0
}

while ($true) {
    if (((Get-Date) - $lastDocTs).TotalSeconds -ge 20) {
        $docCache = Get-DoctorJson
        $lastDocTs = Get-Date
    }
    Render-Snapshot -Doc $docCache -ActiveConvId $watchId

    $endWait = (Get-Date).AddSeconds($IntervalSec)
    while ((Get-Date) -lt $endWait) {
        if ([Console]::KeyAvailable) {
            $key = [Console]::ReadKey($true).Key
            if ($key -eq [ConsoleKey]::Q) { return }
            if ($key -eq [ConsoleKey]::L) { $watchId = "current"; break }
            if ($key -eq [ConsoleKey]::R) { $docCache = Get-DoctorJson; $lastDocTs = Get-Date; break }
            if ($key -eq [ConsoleKey]::N) {
                $list = Get-ConvList
                if ($list.Count -gt 1) {
                    $curFile = Resolve-ConvFile -TargetId $watchId
                    $idx = 0
                    for ($i = 0; $i -lt $list.Count; $i++) { if ($list[$i].FullName -eq $curFile) { $idx = $i; break } }
                    $watchId = $list[($idx + 1) % $list.Count].BaseName
                }
                break
            }
            if ($key -eq [ConsoleKey]::S) {
                $targetConv = if ($watchId -eq "current") { "current" } else { $watchId }
                python $RelayPy swap --conv $targetConv --reason "Doi vai tu PowerShell" | Out-Null
                break
            }
            if ($key -eq [ConsoleKey]::W -and (Test-Path $UiBat)) { Start-Process $UiBat; break }
        }
        Start-Sleep -Milliseconds 150
    }
}
