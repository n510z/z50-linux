param(
    [Parameter(Mandatory=$true)][string]$Command,
    [int]$TimeoutSec = 30,
    [string]$PortName = 'COM3'
)
$ErrorActionPreference = 'Stop'
$port = New-Object System.IO.Ports.SerialPort $PortName, 115200, 'None', 8, 'One'
$port.ReadTimeout = 200
$port.WriteTimeout = 5000
try {
    $port.Open()
    $port.Write("`n")
    Start-Sleep -Milliseconds 250
    $null = $port.ReadExisting()
    $port.Write("$Command`n")
    $sb = [System.Text.StringBuilder]::new()
    $dl = [DateTime]::UtcNow.AddSeconds($TimeoutSec)
    while ([DateTime]::UtcNow -lt $dl) {
        if ($port.BytesToRead -gt 0) {
            $b = New-Object byte[] $port.BytesToRead
            $n = $port.Read($b, 0, $b.Length)
            [void]$sb.Append([Text.Encoding]::ASCII.GetString($b, 0, $n))
            if ($sb.ToString().Contains("z50> ")) { break }
        } else {
            Start-Sleep -Milliseconds 20
        }
    }
    $txt = $sb.ToString().Replace("`r`n", "`n").Replace("`r", "")
    Write-Output $txt
} finally {
    if ($port.IsOpen) { $port.Close() }
}
