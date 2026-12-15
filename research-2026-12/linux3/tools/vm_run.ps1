param(
    [Parameter(Mandatory=$true)][string]$Command,
    [int]$TimeoutSec = 600,
    [int]$Port = 4555
)
$ErrorActionPreference = 'Stop'

function Read-Until($stream, [string]$marker, [int]$timeoutSec) {
    $sb = New-Object System.Text.StringBuilder
    $buf = New-Object byte[] 65536
    $deadline = (Get-Date).AddSeconds($timeoutSec)
    while ((Get-Date) -lt $deadline) {
        if ($stream.DataAvailable) {
            $n = $stream.Read($buf, 0, $buf.Length)
            if ($n -le 0) { break }
            $chunk = [System.Text.Encoding]::UTF8.GetString($buf, 0, $n)
            [void]$sb.Append($chunk)
            if ($sb.ToString().Contains($marker)) {
                return @{ Text = $sb.ToString(); Found = $true }
            }
        } else {
            Start-Sleep -Milliseconds 50
        }
    }
    return @{ Text = $sb.ToString(); Found = $false }
}

$client = $null
for ($i = 0; $i -lt 40; $i++) {
    try {
        $client = New-Object System.Net.Sockets.TcpClient
        $client.Connect('127.0.0.1', $Port)
        break
    } catch {
        $client = $null
        Start-Sleep -Milliseconds 500
    }
}
if (-not $client) { throw "Cannot connect to VM serial on 127.0.0.1:$Port" }

try {
    $stream = $client.GetStream()
    $enc = [System.Text.Encoding]::UTF8
    $nl = $enc.GetBytes("`n")
    $stream.Write($nl, 0, $nl.Length)
    $r = Read-Until $stream "login:" 3
    if ($r.Found) {
        $b = $enc.GetBytes("root`n")
        $stream.Write($b, 0, $b.Length)
        [void](Read-Until $stream "#" 10)
    }
    $setup = $enc.GetBytes("stty -echo 2>/dev/null; export PS1='# '`n")
    $stream.Write($setup, 0, $setup.Length)
    [void](Read-Until $stream "# " 3)

    $tag = [guid]::NewGuid().ToString('N').Substring(0, 8)
    $marker = "__E${tag}_"
    $payload = "( $Command ) 2>&1; echo ${marker}`$?`n"
    $pb = $enc.GetBytes($payload)
    $stream.Write($pb, 0, $pb.Length)

    $res = Read-Until $stream $marker $TimeoutSec
    if (-not $res.Found) {
        $tail = if ($res.Text.Length -gt 8000) { $res.Text.Substring($res.Text.Length - 8000) } else { $res.Text }
        Write-Host $tail
        Write-Error "Timeout after ${TimeoutSec}s waiting for command completion"
        exit 124
    }
    $more = Read-Until $stream "`n" 2
    $full = $res.Text + $more.Text
    $idx = $full.LastIndexOf($marker)
    $out = $full.Substring(0, $idx)
    $statusPart = $full.Substring($idx + $marker.Length).Trim()
    $rc = 0
    if ($statusPart -match '^(\d+)') { $rc = [int]$matches[1] }
    if ($out.Length -gt 20000) { $out = $out.Substring($out.Length - 20000) }
    Write-Host $out
    exit $rc
} finally {
    $client.Close()
}
