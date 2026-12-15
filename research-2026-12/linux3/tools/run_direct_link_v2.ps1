$ErrorActionPreference = 'Stop'
$share = 'C:\Users\user\.gemini\antigravity\scratch\z50-vm\share'
$shTxt = [IO.File]::ReadAllText('Z:\proshivka\linux3\tools\direct_link_v2.sh').Replace("`r`n","`n")
[IO.File]::WriteAllText("$share\direct_link_v2.sh", $shTxt, [Text.UTF8Encoding]::new($false))

# Interrupt leftover make cleanly
$c = New-Object Net.Sockets.TcpClient('127.0.0.1', 4555)
$s = $c.GetStream()
$ctrlc = [byte[]]@(3, 3, 10)
$s.Write($ctrlc, 0, $ctrlc.Length)
Start-Sleep -Seconds 2
$buf = New-Object byte[] 65536
while ($s.DataAvailable) { [void]$s.Read($buf, 0, $buf.Length) }
$c.Close()

& powershell -ExecutionPolicy Bypass -File 'Z:\proshivka\linux3\tools\vm_run.ps1' -Command "killall make arm-none-eabi-gcc cc1 2>/dev/null || true; sleep 1; wget -qO /tmp/direct_link_v2.sh http://10.0.2.2:8088/direct_link_v2.sh && sh /tmp/direct_link_v2.sh" -TimeoutSec 300
$rc = $LASTEXITCODE
if ($rc -eq 0) {
    & powershell -ExecutionPolicy Bypass -File 'Z:\proshivka\linux3\tools\vm_run.ps1' -Command "sync; umount /w 2>/dev/null || true; sync; poweroff" -TimeoutSec 30
}
exit $rc
