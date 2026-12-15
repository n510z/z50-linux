# tools/h264-build — the build chain for the H.264 decoder kernel

[Русская версия](README.ru.md)

Historical scripts of the chain that built the kernel with the test driver of the H.264
decoder (the 0x24070000 block) and carried it to the camera: the first 3840×2160 frame on
2026-12-06, eight frames in a row with matching probe samples by the morning of 2026-12-07
[CAM]. The history, the driver design and the results are in the document
[h264-decoder-on-camera](../../docs/h264-decoder-on-camera.md); the driver sources and the
camera tests live next door, in [tools/kernel](../kernel/README.md). The contents: analysis
of the EG module dump of the stock firmware (callrefs.py, slice.py, workscan.py, workrefs.py,
local_slice.py); cross-checking the probe verifier against a software decode (series_ref.py);
building the kernel in an Alpine VM under QEMU — in one script (pd_build_complete.py) or as
the drain_vm.py → drain_setup.py → drain_compile.py → drain_build.py/drain_export.py chain
with guest.py as the transport; the QEMU check, the kit build and the USB install
(drain_verify_install.py); waiting for the camera and starting the test (drain_wait_camera.py);
merging with the r103-ui desktop kit and installing to the card (install_combined_r103.py).

| Tag | Meaning |
|---|---|
| `[STATIC]` | read from sources, not executed |
| `[QEMU]` | executed in the emulator — not on the camera |
| `[CAM]` | confirmed on the physical camera |

## Files

| File | Purpose |
|---|---|
| [`guest.py`](guest.py) | The transport to the build VM: sends a shell command to the VM console (TCP 127.0.0.1:4655) and returns the output; the zimage mode pulls the zImage out of the VM as base64 with a sha256 check and saves h264-zImage next to itself |
| [`callrefs.py`](callrefs.py) | In the EG module dump, finds BL calls to a given address and pointer words of the "address|1" form; the argument is the destination address |
| [`slice.py`](slice.py) | Disassembles a given range of the same dump with capstone (Thumb), printing the PC-relative literals; the arguments are the start and the end |
| [`workrefs.py`](workrefs.py) | Prints the addresses of the dump's 4-byte words whose values fall into the fixed window 0xc1d770c0–0xc1d77150 |
| [`workscan.py`](workscan.py) | Disassembles two hard-coded ranges of the dump: 0x10518880–0x10518b60 and 0x10518ba0–0x10518d80 |
| [`local_slice.py`](local_slice.py) | The same as slice.py, but over the local copy of the dump eg-video.bin from the chain's working directory; the arguments are the start and the end |
| [`series_ref.py`](series_ref.py) | Software-decodes HC06TEST.264 via PyAV (eight 3840×2160 frames), builds the probe sample records (four points per frame, 128 bytes) and checks them with the verifier from tools/kernel; then makes sure the verifier rejects a truncated series, corrupted pixels, a repeated timestamp and repeated pixels |
| [`pd_build_complete.py`](pd_build_complete.py) | The one-shot all-in build: an HTTP server on 127.0.0.1:8464 serves the three driver sources, the script waits for the login prompt in the pd-final-serial.log journal, logs in over the serial socket, mounts the /dev/vda build tree at /w, installs the cross toolchain via apk, puts the sources into the r76 tree's drivers/soc, bind-mounts the r87 sdhci-milbeaut.c file over them, builds make O=/w/r85-wifi-out -j3 zImage (arm-none-eabi, a hard-coded build timestamp), takes Image/zImage back over HTTP POST with a sha256 check and the work_banks=2x12MiB marker; writes completed-Image.bin and completed-zImage.bin |
| [`pd_export.py`](pd_export.py) | Export only: queries the size and sha256 in the VM, receives Image/zImage over TCP 8465 (the guest pushes them itself via nc), checks the size, the hash and the work_banks=2x12MiB marker; writes the same completed files |
| [`drain_vm.py`](drain_vm.py) | Regenerates drain_setup.py, drain_build.py and drain_export.py from the pd scripts by text substitutions (the drain1-serial.log journal, the first-frame marker, the drain- prefix), boots an Alpine x86_64 netboot VM in QEMU (TCG, 3 vCPU, 4096 MiB, the pd-build.qcow2 disk, serial on TCP 4655, QMP 4656) and runs drain_setup.py; the VM keeps running for the build |
| [`drain_setup.py`](drain_setup.py) | Waits for the login prompt in drain1-serial.log, logs in over the serial socket, mounts /dev/vda at /w, enables the Alpine community repository and installs the build packages: build-base, gcc-arm-none-eabi, binutils-arm-none-eabi, bc, bison, flex, perl, openssl-dev, elfutils-dev, patch |
| [`drain_build.py`](drain_build.py) | The build half of pd_build_complete.py: the HTTP server on 8464, pushing the three sources into drivers/soc, the sdhci-milbeaut.c bind mount, make zImage, the z50_codec_pd1_submit symbol check in System.map, sync |
| [`drain_compile.py`](drain_compile.py) | Waits in drain1-serial.log for the package installation to finish (READY and "OK: … MiB in"), then runs drain_build.py and drain_export.py one after another |
| [`drain_export.py`](drain_export.py) | The pd_export.py variant: the same transfer over TCP 8465, requiring the first-frame marker instead of work_banks; writes drain-Image.bin and drain-zImage.bin |
| [`drain_verify_install.py`](drain_verify_install.py) | Waits for drain-Image.bin/drain-zImage.bin, checks the output drain marker in the uncompressed Image, runs test_h264_pool_arm.py (the QEMU pool and sequence check on the driver kernel) and build_h264_memory_probe.py (assembling the SD kit from r102 with the new kernel into out/h264-linux-drain8) in parallel, requires Z50_SEQUENCE_IDLE_PASS in qemu-pool-test.log, copies the journal and the zImage into the kit and installs the kit onto the camera via bt_console.py install |
| [`drain_wait_camera.py`](drain_wait_camera.py) | Waits up to 180 s for the camera's Linux USB serial port (VID 0x0525, PID 0xa4a7), opens the bt_console console, reads the boot_id, checks that the codec device exposes sequence_samples and that /run/lcd.log carries the lcd-init PASS mark, skips the hard-coded boot_id of the previous run and starts the decoder sequence test from test_h264_power_usb |
| [`install_combined_r103.py`](install_combined_r103.py) | Merges the manifests of the r103-ui-7 desktop kit and the r103+drain8 combined kit into one kit (size and sha256 verification of every file), then installs the boot files onto the card at a hard-coded drive letter: the "is this the right card" check (HC06TEST.264 and H09TABLE.BIN by hash), the refusal on staged leftovers and extra SAPP*.BIN files, a timestamped backup, a staged replacement with rollback on failure, the final verification; writes card-install.json |

## How to use it

The scripts are the record of one specific chain of runs: the workspace paths are hard-coded
in them (the kernel tree copy, the tmp working directories, the output directories), as are
the ports 4655/4656/8464/8465 and the card drive letter, so outside the research environment
they need editing [STATIC]. The order the chain worked in — from the document and the script
texts:

```
# dump analysis and the reference (host, read-only)
python callrefs.py 0x<address>          # BL calls and pointers to the address in the EG dump
python slice.py 0x<start> 0x<end>       # disassembly of a range of the EG dump
python workscan.py                      # the two hard-coded ranges
python workrefs.py                      # words from the fixed window
python series_ref.py                    # probe verifier vs PyAV

# kernel build in the VM
python drain_vm.py                      # the Alpine x86_64 VM + packages (+ drain script regeneration)
python drain_compile.py                 # make zImage, the drain-Image.bin / drain-zImage.bin export
python drain_verify_install.py          # QEMU pool check, kit build, USB install
python drain_wait_camera.py             # wait for the camera and start the decoder sequence test

# alternatives
python pd_build_complete.py             # the one-shot all-in build (a VM with the pd-final-serial.log journal)
python install_combined_r103.py         # merge with r103-ui and install to the card
```

The chain's verification markers: work_banks=2x12MiB in the pd variant, first-frame in
drain_export.py, output drain in drain_verify_install.py, Z50_SEQUENCE_IDLE_PASS in the QEMU
pool check journal, z50_codec_pd1_submit in System.map. Third-party dependencies: capstone
(the disassembly), PyAV (series_ref.py), pyserial (drain_wait_camera.py); the chain calls the
tools/kernel tools (test_h264_pool_arm.py, build_h264_memory_probe.py,
test_h264_power_usb.py) and bt_console.py from the repository root — via their workspace
copies.

## Safety

- `drain_wait_camera.py` opens the camera's USB serial console (VID 0x0525, PID 0xa4a7) and
  starts the decoder test: it cycles the PD1 power domain, opens the clock gates, resets the
  block and submits frames — writes to the camera's hardware registers; per the document,
  reading the unpowered block used to hang the camera.
- `drain_verify_install.py` installs the kit onto the camera over the USB console:
  bt_console.py install writes the boot files to the camera's card with a per-file sha256
  check.
- `install_combined_r103.py` writes the boot files straight to the card at a hard-coded
  drive letter — with a backup, a staged replacement and a rollback on failure.
- The other scripts of the folder touch only the local QEMU VM, the dumps and the host
  files.
- Every step that touches the camera or its card is the owner's decision.

## What is verified and what is not

- The chain ran to the end: the kernel with the driver was built, the QEMU pool and sequence
  check passed (Z50_SEQUENCE_IDLE_PASS) [QEMU], the camera produced the first frame and the
  series of eight 3840×2160 frames in the presentation order with matching probes [CAM]; the
  journals and the details are in the document.
- There is no decoder in QEMU: the correctness of the decoding is verified on the camera
  only [QEMU].
- workscan.py, workrefs.py and the boot_id filter of drain_wait_camera.py are the records of
  one investigation (hard-coded addresses and run identifiers), not reusable tools [STATIC].
- The current driver sources are in tools/kernel; this folder keeps the build, check and
  install pipeline [STATIC].

## License and rights

No file of the folder carries a license header; all are covered by the repository license —
GNU GPL v3.0 or later (the [LICENSE](../../LICENSE) file in the repository root).

## Provenance

tmp: C:\tmp\z50-h264-build — the scripts of the decoder build chain (2026-12-05 — 2026-12-07)
