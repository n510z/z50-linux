param(
    [string]$PortName = 'COM3',
    [string]$StockDir = 'Z:\proshivka\линукс\out\debug-s70l\sys-dump5',
    [string]$OutFile  = 'Z:\proshivka\linux3\runs\diag-07-sys042-diff.txt'
)
$ErrorActionPreference = 'Stop'

$stockFiles = Get-ChildItem -LiteralPath $StockDir -Filter 'syspg_*.bin' | Sort-Object Name
$port = New-Object System.IO.Ports.SerialPort $PortName, 115200, 'None', 8, 'One'
$port.ReadTimeout = 200; $port.WriteTimeout = 5000

function Cmd([string]$c, [int]$t = 10) {
    $port.DiscardInBuffer()
    $port.Write("$c`n")
    $sb = [System.Text.StringBuilder]::new()
    $dl = [DateTime]::UtcNow.AddSeconds($t)
    while ([DateTime]::UtcNow -lt $dl) {
        if ($port.BytesToRead -gt 0) {
            $b = New-Object byte[] $port.BytesToRead
            $n = $port.Read($b, 0, $b.Length)
            [void]$sb.Append([Text.Encoding]::ASCII.GetString($b, 0, $n))
            if ($sb.ToString().Contains("z50> ")) { break }
        } else { Start-Sleep -Milliseconds 10 }
    }
    return $sb.ToString().Replace("`r`n", "`n").Replace("`r", "").Trim()
}

$log = [System.Text.StringBuilder]::new()
function P([string]$s) { [void]$log.AppendLine($s); Write-Output $s }

try {
    $port.Open(); $port.Write("`n"); Start-Sleep -Milliseconds 250; $null = $port.ReadExisting()
    P ("Comparing $($stockFiles.Count) safe 0x042xxxxx pages (stock sys-dump5 vs live Linux COM3)...")

    foreach ($f in $stockFiles) {
        $hexAddr = ($f.BaseName -replace '^syspg_', '')
        $addr = [Convert]::ToUInt32($hexAddr, 16)
        $sbBytes = [System.IO.File]::ReadAllBytes($f.FullName)
        if ($sbBytes.Length -lt 64) { continue }

        $resp = Cmd ('peek 0x{0:x8} 16' -f $addr) 5
        $linWords = [System.Collections.Generic.List[uint32]]::new()
        foreach ($line in ($resp -split "`n")) {
            if ($line -match '^[0-9a-fA-F]{8}:\s*(.+)$') {
                foreach ($tok in ($Matches[1].Trim() -split '\s+')) {
                    if ($tok -match '^[0-9a-fA-F]{8}$') {
                        $linWords.Add([Convert]::ToUInt32($tok, 16))
                    }
                }
            }
        }
        if ($linWords.Count -ne 16) {
            P ("WARN 0x{0:x8}: got {1} words" -f $addr, $linWords.Count)
            continue
        }
        $diffs = @()
        for ($i = 0; $i -lt 16; $i++) {
            $sv = [BitConverter]::ToUInt32($sbBytes, $i * 4)
            $lv = $linWords[$i]
            if ($sv -ne $lv) {
                $diffs += ("  0x{0:x8}: stock=0x{1:x8}  linux=0x{2:x8}" -f ($addr + [uint32]($i*4)), $sv, $lv)
            }
        }
        if ($diffs.Count -gt 0) {
            P ("=== DIFF 0x{0:x8} ({1} words) ===" -f $addr, $diffs.Count)
            foreach ($d in $diffs) { P $d }
        }
    }
    [System.IO.File]::WriteAllText($OutFile, $log.ToString(), [Text.UTF8Encoding]::new($false))
    P "SAVED TO $OutFile"
} finally {
    if ($port.IsOpen) { $port.Close() }
}
