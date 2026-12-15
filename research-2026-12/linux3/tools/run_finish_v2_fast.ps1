$ErrorActionPreference = 'Stop'
$share = 'C:\Users\user\.gemini\antigravity\scratch\z50-vm\share'
$shTxt = [IO.File]::ReadAllText('Z:\proshivka\linux3\tools\finish_v2_fast.sh').Replace("`r`n","`n")
[IO.File]::WriteAllText("$share\finish_v2_fast.sh", $shTxt, [Text.UTF8Encoding]::new($false))

# Send Ctrl-C twice to stop the full make in the VM
$c = New-Object Net.Sockets.TcpClient('127.0.0.1', 4555)
$s = $c.GetStream()
$ctrlc = [byte[]]@(3, 3, 10)
$s.Write($ctrlc, 0, $ctrlc.Length)
Start-Sleep -Seconds 3
$buf = New-Object byte[] 65536
$sb = New-Object Text.StringBuilder
while ($s.DataAvailable) {
    $n = $s.Read($buf, 0, $buf.Length)
    [void]$sb.Append([Text.Encoding]::UTF8.GetString($buf, 0, $n))
}
$c.Close()
Write-Host "=== AFTER CTRL-C ==="
Write-Host $sb.ToString()

# Run fast incremental finish script
& powershell -ExecutionPolicy Bypass -File 'Z:\proshivka\linux3\tools\vm_run.ps1' -Command "killall make arm-none-eabi-gcc cc1 2>/dev/null || true; sleep 1; wget -qO /tmp/finish_v2_fast.sh http://10.0.2.2:8088/finish_v2_fast.sh && sh /tmp/finish_v2_fast.sh" -TimeoutSec 600
$rc = $LASTEXITCODE
if ($rc -eq 0) {
    & powershell -ExecutionPolicy Bypass -File 'Z:\proshivka\linux3\tools\vm_run.ps1' -Command "sync; umount /w 2>/dev/null || true; sync; poweroff" -TimeoutSec 30
}
exit $rc
