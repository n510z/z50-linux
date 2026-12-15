$ErrorActionPreference = 'Stop'
Write-Host "Waiting for Alpine VM to finish booting and reach login prompt..."

function Connect-Serial {
    for ($i = 0; $i -lt 60; $i++) {
        try {
            $c = New-Object System.Net.Sockets.TcpClient
            $c.Connect('127.0.0.1', 4555)
            return $c
        } catch {
            Start-Sleep -Seconds 2
        }
    }
    throw "Serial port 4555 did not open"
}

$c = Connect-Serial
$s = $c.GetStream()
$enc = [System.Text.Encoding]::UTF8
$buf = New-Object byte[] 65536
$sb = New-Object System.Text.StringBuilder
$deadline = (Get-Date).AddSeconds(300)
$gotLogin = $false
$lastPoke = (Get-Date)

while ((Get-Date) -lt $deadline) {
    if ($s.DataAvailable) {
        $n = $s.Read($buf, 0, $buf.Length)
        if ($n -le 0) { break }
        $txt = $enc.GetString($buf, 0, $n)
        [void]$sb.Append($txt)
        if ($sb.ToString() -match 'login:') {
            $gotLogin = $true
            break
        }
    } else {
        if (((Get-Date) - $lastPoke).TotalSeconds -ge 10) {
            $nl = $enc.GetBytes("`n")
            $s.Write($nl, 0, $nl.Length)
            $lastPoke = (Get-Date)
        }
        Start-Sleep -Milliseconds 200
    }
}
$c.Close()

if (-not $gotLogin) {
    Write-Host ($sb.ToString().Substring([Math]::Max(0, $sb.Length - 4000)))
    throw "Did not see login: within 300s"
}
Write-Host "VM reached login:!"

$initCmd = @'
uname -a
mkdir -p /w
modprobe ext4 2>/dev/null || true
mountpoint -q /w || mount -t ext4 /dev/vda /w
ls -la /w
ls -la /w/linux-6.1.176 /w/r76-src /w/r85-wifi-out 2>/dev/null || true
'@
& powershell -ExecutionPolicy Bypass -File 'Z:\proshivka\linux3\tools\vm_run.ps1' -Command $initCmd -TimeoutSec 120
