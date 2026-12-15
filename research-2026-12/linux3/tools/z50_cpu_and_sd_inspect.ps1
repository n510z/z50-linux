$ErrorActionPreference = 'Stop'
$sp = New-Object System.IO.Ports.SerialPort 'COM3', 115200, 'None', 8, 'One'
$sp.ReadTimeout = 1500
$sp.WriteTimeout = 3000
$sp.DtrEnable = $true
$sp.RtsEnable = $true
$sp.Open()

$pyTop = @'
import glob, os, time
def snap():
    out = {}
    for p in glob.glob('/proc/[0-9]*'):
        try:
            pid = p.split('/')[2]
            comm = open(p + '/comm').read().strip()
            st = open(p + '/stat').read()
            rp = st.rfind(')')
            f = st[rp+2:].split()
            out[pid] = (comm, int(f[11]) + int(f[12]))
        except Exception:
            pass
    return out

clk = os.sysconf('SC_CLK_TCK')
a = snap()
t0 = time.monotonic()
time.sleep(3.0)
b = snap()
dt = time.monotonic() - t0
rows = sorted([(b[k][1] - a[k][1], k, b[k][0]) for k in b if k in a], reverse=True)
tot = sum(r[0] for r in rows)
print(f"HZ={clk} dt={dt:.2f}s total_cpu={tot/(clk*dt)*100:.1f}% (of 200% max)")
for d, k, n in rows[:15]:
    if d > 0:
        print(f"  {d/(clk*dt)*100:5.1f}%  pid={k:>5}  {n}")
'@
$b64 = [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes($pyTop))

function Run-Cmd([string]$label, [string]$cmd, [int]$timeoutSec = 20) {
    Write-Host "`n=== $label ==="
    $sp.Write($cmd + "`r`n")
    $sb = New-Object System.Text.StringBuilder
    $deadline = (Get-Date).AddSeconds($timeoutSec)
    while ((Get-Date) -lt $deadline) {
        Start-Sleep -Milliseconds 60
        $d = $sp.ReadExisting()
        if ($d) {
            [void]$sb.Append($d)
            if ($sb.ToString() -match 'z50>\s*$') { break }
        }
    }
    Write-Host ($sb.ToString().Replace("`r`n", "`n").Replace("`r", ""))
}

try {
    $sp.Write("`r`n"); Start-Sleep -Milliseconds 250; [void]$sp.ReadExisting()
    Run-Cmd "LOADAVG" "cat /proc/loadavg" 5
    Run-Cmd "UPLOAD topcpu.py" "sh echo '$b64' | base64 -d > /run/z50-log/H264TEST/topcpu.py" 10
    Run-Cmd "CPU PROFILE (3s)" "user python3 /media/Card/H264TEST/topcpu.py" 15
    Run-Cmd "PEEK SD REGS 0x2a100000..0x2a100048" "peek 0x2a100000 18" 5
    Run-Cmd "PEEK 0x04281000..0x0428101c" "peek 0x04281000 8" 5
} finally {
    $sp.Close()
}
