"""Boot the decoder kernel on QEMU virt and exercise its Linux DMA allocator."""
import gzip
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from pack import entry


def test(kernel):
    qemu = ROOT / "buildenv/z50-go-sdk/qemu/qemu-system-arm.exe"
    dtc = ROOT / "buildenv/temp-tools/z50-dtc-181/mingw64/bin/dtc.exe"
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        hw = ["-cpu", "cortex-a7,neon=off,vfp-d32=off,vfp=off", "-m", "1100",
              "-smp", "2", "-display", "none", "-nic", "none", "-monitor", "none"]
        subprocess.run([qemu, *hw, "-M", "virt,highmem=off,dumpdtb=virt.dtb"],
                       cwd=path, check=True, timeout=60)
        tree = subprocess.check_output([dtc, "-q", "-I", "dtb", "-O", "dts", "virt.dtb"], cwd=path)
        end = tree.rindex(b"};")
        # Same size and no-map semantics as the camera, inside QEMU's own RAM.
        tree = tree[:end] + b"""
            reserved-memory {
                #address-cells = <2>;
                #size-cells = <2>;
                ranges;
                test_pool: h264-dma-pool {
                    compatible = "shared-dma-pool"; no-map;
                    size = <0 0x14000000>; alignment = <0 0x100000>;
                    alloc-ranges = <0 0x60000000 0 0x14000000>;
                };
            };
            video-codec@24070000 {
                compatible = "nikon,z50-h264"; reg = <0 0x24070000 0 0x1000>;
                interrupts = <0 78 4>; memory-region = <&test_pool>;
            };
        """ + tree[end:]
        subprocess.run([dtc, "-q", "-I", "dts", "-O", "dtb", "-o", "test.dtb", "-"],
                       input=tree, cwd=path, check=True)
        script = b"""#!/bin/busybox sh
set -eu
B=/bin/busybox
$B mount -t sysfs sysfs /sys
dev=/sys/bus/platform/devices/24070000.video-codec
$B cat "$dev/dma_probe"
echo 1 > "$dev/test_4k"
$B grep -F 'work_banks=2x12MiB layout_4k=verified' "$dev/dma_probe"
# The generic virt board has no PM controller. Both malformed requests
# and a valid request with no mapped hardware must fail before any I/O.
[ -e "$dev/test_pd1" ]
if echo 1 > "$dev/test_pd1"; then exit 1; fi
if echo cycle-after-lcd > "$dev/test_pd1"; then exit 1; fi
[ -e "$dev/test_core" ]
if echo 1 > "$dev/test_core"; then exit 1; fi
if echo reset-after-lcd > "$dev/test_core"; then exit 1; fi
if echo first-frame-after-lcd > "$dev/test_core"; then exit 1; fi
if [ -e "$dev/sequence_samples" ]; then
    if echo sequence-after-lcd > "$dev/test_core"; then exit 1; fi
    $B grep -x completed=0 "$dev/sequence_samples"
    echo Z50_SEQUENCE_IDLE_PASS
fi
$B grep -x unavailable "$dev/frame_samples"
echo stage-first-frame > "$dev/test_core"
$B echo -n X | $B dd of=/run/z50-log/H264TEST/HC06TEST.264 bs=1 seek=0 conv=notrunc
if echo stage-first-frame > "$dev/test_core"; then exit 1; fi
$B grep -x unavailable "$dev/frame_samples"
echo Z50_FRAME_STAGING_PASS
echo Z50_POOL_PASS
$B poweroff -f
"""
        initrd = (ROOT / "out/linux-r102/INITRD.GZ").read_bytes()
        trace = ROOT / "out/h264-stock-trace"
        fixture = (entry("run", 0o040755) + entry("run/z50-log", 0o040755)
                   + entry("run/z50-log/H264TEST", 0o040755)
                   + entry("run/z50-log/H09TABLE.BIN", 0o100644, (trace/"stock-run10/H09TABLE.BIN").read_bytes())
                   + entry("run/z50-log/H264TEST/HC06TEST.264", 0o100644,
                           (trace/"stock-run07/HC06TEST.264").read_bytes()))
        (path / "test.gz").write_bytes(initrd + gzip.compress(
            fixture + entry("pool-test", 0o100755, script) + entry("TRAILER!!!", 0), mtime=0))
        args = [qemu, *hw, "-M", "virt,highmem=off", "-dtb", "test.dtb",
                "-kernel", kernel.resolve(), "-initrd", "test.gz", "-serial", "stdio",
                "-append", "console=ttyAMA0 rdinit=/pool-test panic=2", "-no-reboot"]
        result = subprocess.run(args, cwd=path, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, timeout=210)
        log = result.stdout.decode(errors="replace")
        (kernel.parent / "qemu-pool-test.log").write_text(log, encoding="utf-8")
        if result.returncode or "Z50_POOL_PASS" not in log or "Z50_FRAME_STAGING_PASS" not in log:
            raise RuntimeError(log[-2400:])
        print("\n".join(line for line in log.splitlines() if "tested_page" in line or "Z50_POOL_PASS" in line))


if __name__ == "__main__":
    test(Path(sys.argv[1]))
