param(
    [string]$PortName = 'COM3',
    [string]$BootDir  = 'Z:\proshivka\linux3\boot'
)
$ErrorActionPreference = 'Stop'

$port = New-Object System.IO.Ports.SerialPort $PortName, 115200, 'None', 8, 'One'
$port.ReadTimeout = 200; $port.WriteTimeout = 5000

function Cmd([string]$c, [int]$t = 15) {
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

function Upload-File([string]$localPath, [string]$remotePath) {
    $bytes = [System.IO.File]::ReadAllBytes($localPath)
    $wantSha = (Get-FileHash -LiteralPath $localPath -Algorithm SHA256).Hash.ToLowerInvariant()
    $b64 = [Convert]::ToBase64String($bytes)
    $tmpRemote = "$remotePath.new"
    $b64Remote = "$remotePath.b64"
    $null = Cmd "sh rm -f '$tmpRemote' '$b64Remote'" 5
    for ($i = 0; $i -lt $b64.Length; $i += 512) {
        $chunk = $b64.Substring($i, [Math]::Min(512, $b64.Length - $i))
        $null = Cmd "sh printf '%s' '$chunk' >> '$b64Remote'" 5
    }
    $null = Cmd "sh base64 -d '$b64Remote' > '$tmpRemote' && rm -f '$b64Remote'" 10
    $got = Cmd "sha256 $tmpRemote" 10
    if ($got -notmatch $wantSha) {
        $null = Cmd "sh rm -f '$tmpRemote'" 5
        throw "SHA-256 mismatch uploading $localPath -> $tmpRemote (want $wantSha, got $got)"
    }
    $null = Cmd "sh mv -f '$tmpRemote' '$remotePath' && sync" 10
    $finalSha = Cmd "sha256 $remotePath" 10
    if ($finalSha -notmatch $wantSha) { throw "Final readback SHA mismatch for $remotePath" }
    Write-Output ("UPLOADED & VERIFIED {0} ({1} bytes, sha256={2})" -f $remotePath, $bytes.Length, $wantSha)
}

try {
    $port.Open(); $port.Write("`n"); Start-Sleep -Milliseconds 250; $null = $port.ReadExisting()
    Upload-File (Join-Path $BootDir 'LNXSTG.BIN') '/run/z50-log/LNXSTG.BIN'
    Upload-File (Join-Path $BootDir 'SAPP.BIN')   '/run/z50-log/SAPP.BIN'
} finally {
    if ($port.IsOpen) { $port.Close() }
}
