# Toggle Co-Pilot Pause / Resume
$rootDir = "C:\New folder\Lập trình nâng cao\Ubuntu"
$globalFlag = Join-Path $rootDir ".copilot_pause"

$flags = @($globalFlag)
Get-ChildItem -Path $rootDir -Filter ".copilot_pause" -Recurse -Force -ErrorAction SilentlyContinue | ForEach-Object {
    $flags += $_.FullName
}

$anyExists = $false
foreach ($f in $flags) {
    if (Test-Path $f) { $anyExists = $true; break }
}

if ($anyExists) {
    foreach ($f in ($flags | Select-Object -Unique)) {
        Remove-Item -Path $f -Force -ErrorAction SilentlyContinue
    }
    try {
        [System.Console]::Beep(600, 90)
        [System.Console]::Beep(900, 140)
    } catch {}
    Write-Host "[+] DA TIEP TUC GO (RESUME)!"
} else {
    New-Item -ItemType File -Path $globalFlag -Force | Out-Null
    try {
        [System.Console]::Beep(1000, 180)
    } catch {}
    Write-Host "[!] DA TAM DUNG DE DOC CODE (PAUSE)!"
}
