$ErrorActionPreference = 'Stop'
$sp = New-Object System.IO.Ports.SerialPort 'COM3', 115200, 'None', 8, 'One'
$sp.ReadTimeout = 1500
$sp.WriteTimeout = 3000
$sp.DtrEnable = $true
$sp.RtsEnable = $true
$sp.Open()

$logPath = 'Z:\proshivka\linux3\runs\diag-14-stream-and-gevg.txt'
$out = New-Object System.Text.StringBuilder

function Run-Cmd([string]$label, [string]$cmd, [int]$timeoutSec = 30) {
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

$pyCode = @'
import ctypes, fcntl, os, struct, sys, time

IOC_START = (3 << 30) | (24 << 16) | (ord('Z') << 8) | 0x10
IOC_STEP  = (3 << 30) | (56 << 16) | (ord('Z') << 8) | 0x11
IOC_DRAIN = (3 << 30) | (56 << 16) | (ord('Z') << 8) | 0x12
IOC_STOP  = (ord('Z') << 8) | 0x13

path = sys.argv[1]
nframes = int(sys.argv[2])
blit = int(sys.argv[3])

data = open(path, 'rb').read()
buf = (ctypes.c_ubyte * len(data)).from_buffer_copy(data)
ptr = ctypes.addressof(buf)

fd = os.open('/dev/z50-h264', os.O_RDWR)
try:
    start = bytearray(struct.pack('<6I', 3840, 2160, 0xdfc00000 if blit else 0, 1 if blit else 0, 0, 0))
    fcntl.ioctl(fd, IOC_START, start, True)
    w, h, lcd, flg, cap, pool = struct.unpack('<6I', start)
    print(f"START ok: {w}x{h} pool=0x{pool:08x} cap={cap} blit={blit}")

    t0 = time.monotonic()
    got = 0
    dec_sum = 0
    blit_sum = 0
    for i in range(nframes):
        step = bytearray(struct.pack('<Q11I4x',
            ptr if i == 0 else 0,
            len(data) if i == 0 else 0,
            0, 1 if blit else 0,
            0, 0, 0, 0, 0, 0, 0, 0))
        fcntl.ioctl(fd, IOC_STEP, step, True)
        _, _, _, _, gf, bank, ydma, cdma, cw, ch, dus, bus = struct.unpack('<Q11I4x', step)
        dec_sum += dus
        blit_sum += bus
        if gf:
            got += 1
        if i < 5 or i == nframes - 1:
            print(f"  step {i+1}: got={gf} bank={bank} y=0x{ydma:08x} uv=0x{cdma:08x} {cw}x{ch} dec={dus}us blit={bus}us")

    drain = bytearray(struct.pack('<Q11I4x', 0, 0, 0, 1 if blit else 0, 0, 0, 0, 0, 0, 0, 0, 0))
    fcntl.ioctl(fd, IOC_DRAIN, drain, True)
    _, _, _, _, gf, bank, ydma, cdma, cw, ch, dus, bus = struct.unpack('<Q11I4x', drain)
    blit_sum += bus
    if gf:
        got += 1
    dt = time.monotonic() - t0
    print(f"DONE: steps={nframes} outputs={got} wall={dt:.3f}s ({got/dt:.2f} fps) avg_dec={dec_sum/nframes/1000:.2f}ms avg_blit={blit_sum/max(got,1)/1000:.2f}ms")
finally:
    try:
        fcntl.ioctl(fd, IOC_STOP)
    except Exception:
        pass
    os.close(fd)
'@

$pyB64 = [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes($pyCode))

try {
    $sp.Write("`r`n")
    Start-Sleep -Milliseconds 250
    [void]$sp.ReadExisting()

    Run-Cmd "CHECK USER MOUNTS" "user sh -c 'ls -la /dev/z50* /mnt /media /run /sdcard 2>&1; cat /proc/mounts'" 10
    Run-Cmd "UPLOAD /run/z50-log/play4k.py" "sh cp /run/play4k.py /run/z50-log/play4k.py && ls -la /run/z50-log/play4k.py" 10
    Run-Cmd "RUN play4k.py DECODE ONLY (HC06TEST.264, 8 frames)" "user python3 /run/z50-log/play4k.py /run/z50-log/H264TEST/HC06TEST.264 8 0" 30
    Run-Cmd "RUN play4k.py DECODE + GEVG LCD BLIT (HC06TEST.264, 8 frames)" "user python3 /run/z50-log/play4k.py /run/z50-log/H264TEST/HC06TEST.264 8 1" 30
    Run-Cmd "DMESG TAIL" "dmesg 20" 10
} finally {
    $sp.Close()
    [System.IO.File]::WriteAllText($logPath, $out.ToString(), [System.Text.Encoding]::UTF8)
    Write-Host "`nSaved to $logPath"
}
