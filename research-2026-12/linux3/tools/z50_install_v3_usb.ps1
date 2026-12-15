param(
    [string]$PortName = 'COM3',
    [string]$BootDir  = 'Z:\proshivka\linux3\boot'
)
$ErrorActionPreference = 'Stop'

$port = New-Object System.IO.Ports.SerialPort $PortName, 115200, 'None', 8, 'One'
$port.ReadTimeout = 500
$port.WriteTimeout = 5000
$port.DtrEnable = $true
$port.RtsEnable = $true

function Cmd([string]$c, [int]$timeoutSec = 20) {
    $port.Write("$c`n")
    $sb = [System.Text.StringBuilder]::new()
    $dl = [DateTime]::UtcNow.AddSeconds($timeoutSec)
    while ([DateTime]::UtcNow -lt $dl) {
        if ($port.BytesToRead -gt 0) {
            $b = New-Object byte[] $port.BytesToRead
            $n = $port.Read($b, 0, $b.Length)
            [void]$sb.Append([Text.Encoding]::ASCII.GetString($b, 0, $n))
            if ($sb.ToString().Contains("z50> ")) { break }
        } else {
            Start-Sleep -Milliseconds 2
        }
    }
    return $sb.ToString().Replace("`r`n", "`n").Replace("`r", "").Trim()
}

function Upload-Native([string]$localPath, [string]$remotePath) {
    $bytes = [System.IO.File]::ReadAllBytes($localPath)
    $sha = (Get-FileHash -LiteralPath $localPath -Algorithm SHA256).Hash.ToLowerInvariant()
    $len = $bytes.Length
    Write-Host ("Uploading {0} ({1} bytes, sha256={2}) -> {3} ..." -f [IO.Path]::GetFileName($localPath), $len, $sha.Substring(0,12), $remotePath)
    $r = Cmd "upload begin $remotePath $len" 15
    if ($r -notmatch "ready $len") { throw "upload begin failed: $r" }

    $chunkBytes = 2304
    $seq = 0
    $sw = [Diagnostics.Stopwatch]::StartNew()
    for ($off = 0; $off -lt $len; $off += $chunkBytes) {
        $n = [Math]::Min($chunkBytes, $len - $off)
        $b64 = [Convert]::ToBase64String($bytes, $off, $n)
        $r = Cmd "upload data $seq $b64" 15
        if ($r -notmatch "ok $($seq + 1)") {
            throw "upload data seq=$seq failed: $r"
        }
        $seq++
        if (($seq % 500) -eq 0) {
            $pct = [Math]::Round(100.0 * ($off + $n) / $len, 1)
            $kbps = [Math]::Round(($off + $n) / 1024.0 / [Math]::Max(0.1, $sw.Elapsed.TotalSeconds), 1)
            Write-Host ("  ... {0}% ({1} KiB/s)" -f $pct, $kbps)
        }
    }
    $r = Cmd "upload end $sha" 30
    if ($r -notmatch "saved " -or $r -notmatch $sha) {
        throw "upload end failed: $r"
    }
    Write-Host ("  VERIFIED {0} in {1:N1}s ({2} KiB/s)" -f $remotePath, $sw.Elapsed.TotalSeconds, [Math]::Round($len/1024.0/[Math]::Max(0.1,$sw.Elapsed.TotalSeconds),1))
}

try {
    $port.Open()
    Start-Sleep -Milliseconds 150
    [void]$port.ReadExisting()
    $null = Cmd "" 5

    # Back up current v2 files on SD before replacing
    $bk = Cmd "sh if [ ! -d /run/z50-log/linux-backup-linux3-v2 ]; then mkdir -p /run/z50-log/linux-backup-linux3-v2 && cp /run/z50-log/ZIMAGE /run/z50-log/INITRD.GZ /run/z50-log/Z50.DTB /run/z50-log/LNXSTG.BIN /run/z50-log/SAPP.BIN /run/z50-log/linux-backup-linux3-v2/ && sync && echo BACKUP_V2_OK; else echo BACKUP_V2_EXISTS; fi" 30
    Write-Host "=== BACKUP v2 ==="
    Write-Host $bk

    Upload-Native (Join-Path $BootDir 'INITRD.GZ')  '/run/z50-log/INITRD.GZ.new'
    Upload-Native (Join-Path $BootDir 'Z50.DTB')    '/run/z50-log/Z50.DTB.new'
    Upload-Native (Join-Path $BootDir 'LNXSTG.BIN') '/run/z50-log/LNXSTG.BIN.new'
    Upload-Native (Join-Path $BootDir 'SAPP.BIN')   '/run/z50-log/SAPP.BIN.new'

    $act = Cmd "activate" 30
    Write-Host "=== ACTIVATE ==="
    Write-Host $act
    $null = Cmd "sh sync" 15
    $chk = Cmd "sha256 /run/z50-log/ZIMAGE /run/z50-log/INITRD.GZ /run/z50-log/Z50.DTB /run/z50-log/LNXSTG.BIN /run/z50-log/SAPP.BIN" 30
    Write-Host "=== FINAL SD SHA-256 ==="
    Write-Host $chk
} finally {
    if ($port.IsOpen) { $port.Close() }
}
