# Shared COM3 helpers for the Z50 debug shell: Z50-Cmd, Z50-Upload.
# usage: . Z:\proshivka\linux3\tools\z50_serial.ps1 ; Z50-Open ; Z50-Cmd "sh uname -a" ; Z50-Close
$script:Z50Port = $null

function Z50-Open([string]$PortName = 'COM3') {
    $script:Z50Port = New-Object System.IO.Ports.SerialPort $PortName, 115200, 'None', 8, 'One'
    $script:Z50Port.ReadTimeout = 200; $script:Z50Port.WriteTimeout = 5000
    $script:Z50Port.DtrEnable = $true; $script:Z50Port.RtsEnable = $true
    $script:Z50Port.Open(); $script:Z50Port.Write("`n"); Start-Sleep -Milliseconds 300
    $null = $script:Z50Port.ReadExisting()
}

function Z50-Close { if ($script:Z50Port -and $script:Z50Port.IsOpen) { $script:Z50Port.Close() } }

function Z50-Cmd([string]$c, [int]$t = 15) {
    $p = $script:Z50Port
    $p.DiscardInBuffer(); $p.Write("$c`n")
    $sb = [System.Text.StringBuilder]::new()
    $dl = [DateTime]::UtcNow.AddSeconds($t)
    while ([DateTime]::UtcNow -lt $dl) {
        if ($p.BytesToRead -gt 0) {
            $b = New-Object byte[] $p.BytesToRead
            $n = $p.Read($b, 0, $b.Length)
            [void]$sb.Append([Text.Encoding]::ASCII.GetString($b, 0, $n))
            if ($sb.ToString() -match 'z50> ?$') { break }
        } else { Start-Sleep -Milliseconds 10 }
    }
    return $sb.ToString().Replace("`r`n", "`n").Replace("`r", "").Replace('z50> ', '').Trim()
}

function Z50-Upload([string]$localPath, [string]$remotePath) {
    $bytes = [System.IO.File]::ReadAllBytes($localPath)
    $want = (Get-FileHash -LiteralPath $localPath -Algorithm SHA256).Hash.ToLowerInvariant()
    $b64 = [Convert]::ToBase64String($bytes)
    $null = Z50-Cmd "sh rm -f '$remotePath.b64'" 5
    for ($i = 0; $i -lt $b64.Length; $i += 512) {
        $chunk = $b64.Substring($i, [Math]::Min(512, $b64.Length - $i))
        $null = Z50-Cmd "sh printf '%s' '$chunk' >> '$remotePath.b64'" 5
    }
    $null = Z50-Cmd "sh base64 -d '$remotePath.b64' > '$remotePath' && rm -f '$remotePath.b64'" 10
    $got = Z50-Cmd "sh sha256sum '$remotePath'" 10
    if ($got -notmatch $want) { throw "SHA-256 mismatch for $remotePath : $got" }
    "uploaded $remotePath ($($bytes.Length) B)"
}

function Z50-Download([string]$remotePath, [string]$localPath, [int]$chunk = 12288) {
    $size = [int]((Z50-Cmd "sh stat -c %s '$remotePath'" 10) -split "`n" | Where-Object { $_ -match '^\d+$' } | Select-Object -First 1)
    $ms = New-Object System.IO.MemoryStream
    for ($off = 0; $off -lt $size; $off += $chunk) {
        $blk = [int]($off / $chunk)
        $bytes = $null
        for ($try = 0; $try -lt 5 -and -not $bytes; $try++) {
            $o = Z50-Cmd "sh dd if='$remotePath' bs=$chunk skip=$blk count=1 2>/dev/null | base64 -w 0; echo; dd if='$remotePath' bs=$chunk skip=$blk count=1 2>/dev/null | md5sum" 20
            $lines = $o -split "`n" | ForEach-Object { $_.Trim() }
            $md5 = ($lines | Where-Object { $_ -match '^[0-9a-f]{32}\s+-$' } | Select-Object -First 1)
            $b = ($lines | Where-Object { $_ -match '^[A-Za-z0-9+/=]{4,}$' -and $_ -notmatch '^[0-9a-f]{32}$' }) -join ''
            try { $cand = [Convert]::FromBase64String($b) } catch { continue }
            if (-not $md5) { continue }
            $h = -join ([Security.Cryptography.MD5]::Create().ComputeHash($cand) | ForEach-Object { $_.ToString('x2') })
            if ($md5.StartsWith($h)) { $bytes = $cand }
        }
        if (-not $bytes) { throw "chunk $blk of $remotePath failed 5 times" }
        $ms.Write($bytes, 0, $bytes.Length)
    }
    [IO.File]::WriteAllBytes($localPath, $ms.ToArray())
    $want = (((Z50-Cmd "sh sha256sum '$remotePath'" 10) -replace '\s','') -split '/')[0]
    $got = (Get-FileHash $localPath -Algorithm SHA256).Hash.ToLowerInvariant()
    if (-not $want.StartsWith($got)) { throw "download sha mismatch $remotePath want=$want got=$got" }
    "downloaded $remotePath -> $localPath ($($ms.Length) B)"
}
