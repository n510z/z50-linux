# desktop — the on-camera X desktop

[Русская версия](README.ru.md)

The "full desktop" layer of the r9x+ kits: `INITRD.GZ` carries a minimal
Debian armel (soft-float!), and `DESK93.SFS` is a squashfs with the X stack
(Xvfb + JWM) that `/init` mounts when present. Verified **in QEMU only**
(r93–r99); only the base level was carried to the camera (internet and local
video confirmed, `out/camera-runs/r100-*`). In the camera run of 2026-12-07 02:41 the
previous r102 init reached `desktop.x11-ready` (the kernel with the decoder driver, the
desktop from the card); the r103-ui kit itself was not accepted on the camera. The r103 changes and the stand numbers —
[docs/ui-kit-r103.md](../docs/ui-kit-r103.md); why the desktop is slow and how to
measure without deceiving yourself — [docs/theories.md](../docs/theories.md).

| File | Purpose |
|---|---|
| [`build-rootfs.sh`](build-rootfs.sh) | builds the base Debian armel rootfs |
| [`build-app-layer.sh`](build-app-layer.sh) | builds the application layer (`DESK93.SFS`) |
| [`mount.sh`](mount.sh) | mounts the layers; in r103 — the base and media layers straight from the card, the 32 MiB tmpfs upper layer |
| [`session.sh`](session.sh) | the X session; in r103 — `GTK_CSD=0` (JWM draws the frames), one input process, the prelaunched Settings, the prewarm |
| [`launch.sh`](launch.sh) | program autostart; in r103 — the Settings submenu, a window search every 0.2 s, the `last-launch` mark |
| `jwmrc` | the JWM menu; in r103 — a Settings submenu with direct items (Display, Keyboard, Mouse); JWM draws the window frames |
| [`input.py`](input.py) | USB-HID input; in r103 — the XDamage rectangle ring (DeltaRectangles), the short 5+15 ms click, the `last-input` mark |
| [`focus.py`](focus.py), [`hid_reports.py`](hid_reports.py), [`hid_smoke.py`](hid_smoke.py), [`home_smoke.py`](home_smoke.py) | window focus, HID reports, desktop smoke tests |
| [`prewarm.py`](prewarm.py) | the background page-cache warm-up (r103): ~125 MiB — fonts, icons, GTK, WebKit — in 1 MiB pieces during idle windows |
| [`h264_feed.py`](h264_feed.py) | makes the test bitstream `HC06TEST.264` from the first eight access units of a stock movie (see the docstring) |
| [`bluetooth.py`](bluetooth.py), [`bluetooth-store.sh`](bluetooth-store.sh), `bt-bus.conf` | the bluetoothd/D-Bus HID pairing agent |
| [`browser.py`](browser.py), [`test_browser_arm.py`](test_browser_arm.py) | the WebKit browser on an Xvfb frame; ARM tests |
| [`youtube.py`](youtube.py), [`pack_youtube.py`](pack_youtube.py), [`lcd_video.py`](lcd_video.py), [`video_timing.py`](video_timing.py) | the YouTube layer (yt-dlp/Invidious + mpv), video output to the LCD scanout, timings |
| [`vlc_smoke.py`](vlc_smoke.py), [`web_video_smoke.py`](web_video_smoke.py), [`smoke.py`](smoke.py) | VLC and in-browser video checks |
| [`wallpaper.jpg`](wallpaper.jpg) | the desktop wallpaper |

![The desktop wallpaper (`wallpaper.jpg`): a medieval warrior with a sword and a shield. The desktop layer shows this JPEG as the splash image — on the camera it is the first LCD frame before X comes up (the r98 chronology is in z50-cpu-perf).](wallpaper.jpg)

The wallpaper photograph is published with the repository by the decision of the project
maintainers (2026-12-06), under the repository license. To use your own picture, put any
720×480 JPEG in its place — the build scripts and the desktop code read the file by name.

ABI quirk: everything is built **armel soft-float** — VFP/NEON are absent from
the silicon, armhf does not execute. Performance estimates and the browser
verdict — [docs/roadmap.md](../docs/roadmap.md) §5; kit building —
[docs/build.md](../docs/build.md) §2.

## Provenance

workspace: [`линукс/desktop`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/desktop) — the original folder of the r93–r102 kit desktop layer (2026-12-04 — 2026-12-05); the scripts and configs were copied into the repository, the build working directories (`debian-armel/`) are not included
workspace: [`linux2/src/desktop`](../research-2026-12/linux2-r103/src/desktop/) — the r103-ui desktop layer (2026-12-06 — 2026-12-07)
