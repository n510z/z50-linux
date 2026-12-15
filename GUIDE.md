# z50-linux · guide: Linux 6.1 on a Nikon Z50 (as of 2026-12-16)

[Русская версия](GUIDE.ru.md) · all documents — [DOCS-INDEX.md](DOCS-INDEX.md)

[Ready 11-file ZIP and SHA-256](https://github.com/n510z/z50-linux/releases/tag/retro3-33b2)

Linux starts **from the card** through the `SAPP.BIN` service loader; Nikon's firmware is not changed — without the button
combination (or without the card) the camera boots as usual.

<!-- gallery-block -->
## At a glance

<img src="research-2026-12/linux3/runs/gevg-lab/player_lch_live.png" width="380" alt="player_lch_live.png"> <img src="out/ui-bench/r103-1/2-settings-open.png" width="380" alt="2-settings-open.png">

`[CAM]` Linux player on the camera · `[QEMU]` The r103 desktop with Settings.

All pictures with captions — [GALLERY.md](GALLERY.md).

## 1. Choosing a kit

**[Download Linux 33B.2 + RETRO3 for Z50](https://github.com/n510z/z50-linux/releases/tag/retro3-33b2)**. Choose `Z50-Linux-33B2-RETRO3-desktop.zip` and both SHA-256 files. Check the ZIP against `ZIP-SHA256.txt` and extract it on your PC. No compilation is needed.

[Nine-file package](https://github.com/n510z/z50-open-gate/blob/main/collection/releases/linux/Z50-Linux-33B2-RETRO3-FULL/README.md) · [Desktop layers](https://github.com/n510z/z50-open-gate/blob/main/collection/releases/linux/desktop-layers-33B2/README.md). The older ZIP labelled FULL lacks both SFS files and cannot start the desktop on a blank card. RETRO3 was tested in QEMU. The entire kit still needs a cold boot test on a Z50.

## 2. Installation

1. Turn the camera off. Use a reader and a dedicated camera-formatted card. Back up existing files with paths for rollback.
2. Copy the extracted files to the card root, preserving `RETRO/PLAYER.TGZ`. Keep `DESK3D.SFS` and `MEDIA3D.SFS` in the root. Copy `SAPP.BIN` last.
3. Compare all 11 files with `SHA256.txt` from the release and safely eject the card.
4. Put your games in `ROMS/NES`, `ROMS/SNES` and `ROMS/SEGA`. Keep your existing `Z50LINUX` profile folder. Settings persistence after reboot on a new card needs testing.

## 3. Start and power-off

**[Watch the boot sequence on YouTube from 00:22 (in Russian)](https://youtu.be/uACvmyoeXV8?t=22)**

- **Start:** with the camera off, hold **▶ (Playback) + MENU + OK** and power on. Boot times vary by build and card.
- **Normal camera:** power on without buttons — Nikon's firmware boots.
- Save your work and leave the lever in OFF until shutdown and card activity finish. The owner confirmed a return to Nikon with USB disconnected. Shutdown with USB connected needs testing. [Power](research-2026-12/linux3/docs/27-SNES-USB-AUDIO-RU.md)
- **A new kit** takes effect only after a full power cycle.

## 4. What 33B.2 + RETRO3 has

| Feature | How | Status |
|---|---|---|
| desktop, quick settings, file manager, virtual keyboard, touch | touch screen, multi-selector | `[CAM]` (v4–v32) |
| z50play4k video player (hardware H.264, camera MOVs) | file manager → MOV | `[CAM]` (v4–v32) · [Measurements and logs](docs/dec2026/4K-PLAYBACK.md) |
| speaker sound (WM8962 via SIO6) | — | `[CAM]` temporary pcm33 test. [Audio and LCD log](research-2026-12/linux3/runs/audio32/live-display33.txt) |
| volume 0–30 | rear wheel next to AE-L/AF-L, scale on the right for 1.8 s | `[QEMU]` (33B.2) |
| Wi-Fi (saved profile), Bluetooth, 8BitDo Pro 2 pad | settings | `[CAM]` [Wi-Fi and WebKit](research-2026-12/linux3/docs/16-V4V-NET-BOOT-RU.md) (v4v), [8BitDo](research-2026-12/linux3/docs/28-PAD-SNES-A7-RU.md) (v27, RAM) |
| NES (FCEUmm; Mednafen via the "Core" button), SNES (Snes9x), Sega (PicoDrive) | ROMs in `ROMS\…`; exit — hold Select + Start | `[QEMU]` About 50–60 game ticks/s in the original tests. NES ran at 36.4 ticks/s in a [recheck](research-2026-12/sega-builds-logs/retro3-recheck-20261216/README.md). [RETRO3 tests](research-2026-12/sega-builds-logs/20261216-005907) |
| MOV with sound (PCM sowt 48 kHz) | player | `[QEMU]` 16 kHz mono PCM at a test sink |

The ▶ button in games needs learning ("▶ Learn", 15 s) — [src-linux4-v32/RETRO-24-RU.md](src-linux4-v32/RETRO-24-RU.md).
Missing: ALSA, Bluetooth audio, HDMI, sensor/recording from Linux.

## 5. Rollback

Restore the complete saved set. The [updates directory](https://github.com/n510z/z50-open-gate/tree/main/collection/releases/linux/updates) has rollbacks from 33A to v32 and from 33B to 33A. Returning from 33B.2 to 33B needs your own five-file backup. The archived instructions mention `Z50-33B-rollback.zip`, which is absent from this folder.

## 6. Building

[README](README.md) documents the verified RETRO3 rebuild on top of 33B.2. Rebuilding the base separately with `BUILD_STAGE_B2.bat` requires the original `linux4-stageB2` tree including the images in `runs` and `boot/backup-v3d/ZIMAGE`. The `src-linux4-stageB2` and `build-kit-stageB2` directories alone lack inputs listed in `kit/sha256.json`.

## 7. If it does not boot

| Symptom | Action |
|---|---|
| Nikon boots instead of Linux | hold ▶ + MENU + OK **before** powering on; check that `SAPP.BIN` is in the root and hashes match |
| steady LED, black screen | verify the hashes and check the log. Restore a matched set if needed. `KERNLOG.BIN` log — [docs/boot-on-camera.md](docs/boot-on-camera.md) |
| camera "hangs" | remove and reinsert the battery; without buttons Nikon boots |

## 8. Documents

[DOCS-INDEX.md](DOCS-INDEX.md): builds and updates, sound, speed/4K/hardware, experiment log, v3d/v4 line, retro and power.
Earlier documentation (drivers, boot, H.264 decoder, pitfalls) — [docs/](docs).
