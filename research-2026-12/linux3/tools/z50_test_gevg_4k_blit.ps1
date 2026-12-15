$ErrorActionPreference = 'Stop'
$sp = New-Object System.IO.Ports.SerialPort 'COM3', 115200, 'None', 8, 'One'
$sp.ReadTimeout = 1500
$sp.WriteTimeout = 3000
$sp.DtrEnable = $true
$sp.RtsEnable = $true
$sp.Open()

$logPath = 'Z:\proshivka\linux3\runs\diag-17-gevg-4k-blit.txt'
$out = New-Object System.Text.StringBuilder

function Run-Cmd([string]$label, [string]$cmd, [int]$timeoutSec = 25) {
    $hdr = "`n=== $label ==="
    Write-Host $hdr
    [void]$out.AppendLine($hdr)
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
    $txt = $sb.ToString().Replace("`r`n", "`n").Replace("`r", "")
    Write-Host $txt
    [void]$out.AppendLine($txt)
}

$pyGevg = @'
import fcntl, os, struct, sys, time

IOC_BLIT = (3 << 30) | (56 << 16) | (ord('Z') << 8) | 0x20

dst_dma = int(sys.argv[1], 0)
count = int(sys.argv[2])
fd = os.open('/dev/z50-gevg', os.O_RDWR)
try:
    t0 = time.monotonic()
    us_list = []
    for i in range(count):
        # 4K NV12 frame in h264 pool (bank i % 8 at 0xb1000000 + bank*0xbe0000? Let's use 0xb1000000)
        y_dma = 0xb1000000
        uv_dma = y_dma + 3840 * 2160
        req = bytearray(struct.pack('<14I',
            y_dma, uv_dma, 3840, 2160, 0x105,
            dst_dma, 720, 480, 0x106,
            0, 37, 720, 405, 0))
        fcntl.ioctl(fd, IOC_BLIT, req, True)
        vals = struct.unpack('<14I', req)
        us_list.append(vals[13])
    dt = time.monotonic() - t0
    print(f"GEVG 4K NV12->720x405 Y0Y1UV (dst=0x{dst_dma:08x}, n={count}): wall={dt*1000:.2f}ms ({count/dt:.1f} fps) hw_us={us_list} avg_hw={sum(us_list)/len(us_list):.1f}us")
finally:
    os.close(fd)
'@

$pyB64 = [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes($pyGevg))

try {
    $sp.Write("`r`n")
    Start-Sleep -Milliseconds 250
    [void]$sp.ReadExisting()

    Run-Cmd "GEVG STOCK MASK BENCHMARK" "write /sys/devices/platform/20180000.graphics/test_draw stock-mask-benchmark-after-lcd" 20
    Run-Cmd "GEVG RESULT & DMESG" "cat /sys/devices/platform/20180000.graphics/test_draw" 5
    Run-Cmd "DMESG GEVG BENCH" "dmesg 10" 10
    Run-Cmd "UPLOAD gevg_test.py" "sh echo '$pyB64' | base64 -d > /run/z50-log/H264TEST/gevg_test.py" 10
    Run-Cmd "GEVG 4K NV12->Y0Y1UV TO ARENA (10x)" "user python3 /media/Card/H264TEST/gevg_test.py 0xcd010040 10" 20
    Run-Cmd "GEVG 4K NV12->Y0Y1UV TO LIVE LCD 0xdfc00000 (10x)" "user python3 /media/Card/H264TEST/gevg_test.py 0xdfc00000 10" 20
    Run-Cmd "DMESG AFTER GEVG BLIT" "dmesg 12" 10
    Run-Cmd "CPU TOP SNAPSHOT (proc stat)" "user python3 -c 'import glob,os,time; s=lambda:{p.split(\"/\")[2]:(open(p+\"/comm\").read().strip(),sum(int(x) for x in open(p+\"/stat\").read().split()[13:15])) for p in glob.glob(\"/proc/[0-9]*\") if os.path.exists(p+\"/stat\")}; a=s(); time.sleep(2); b=s(); rows=sorted([(b[k][1]-a[k][1],k,b[k][0]) for k in b if k in a],reverse=True)[:12]; print(\"\\n\".join(f\"{d/5.0:5.1f}% pid={k} {n}\" for d,k,n in rows))'" 15
} finally {
    $sp.Close()
    [System.IO.File]::WriteAllText($logPath, $out.ToString(), [System.Text.Encoding]::UTF8)
    Write-Host "`nSaved to $logPath"
}
