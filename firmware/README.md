# Firmware: what is here and what is not

[Русская версия](README.ru.md)

The firmware binaries are **absent from this directory** — they are proprietary
and are not part of the git tree. This file describes what they are, how to
obtain them and how they are used.

## BCM4345C0.hcd — the Bluetooth chip patch RAM (not in the tree)

The patch RAM (patchram) of the Broadcom BCM43455 Bluetooth chip, extracted
from the stock Nikon Z50 firmware image (the chip version
`BCM4345C0_003.001.025.0187.0364`, 328 records, 65 125 bytes).

- SHA-256: `872fe5ae1ea5a71b1074a4884cb78e843a159d4f9e423a84c16ec68ac0f877e6`
- How to obtain it:
  1. `python3 extract_bt_patch.py` from the repository root — extracts the
     file from the stock EG firmware image; this is the exact copy for your
     camera (the same version as in the table above);
  2. the [linux-firmware](https://git.kernel.org/pub/scm/linux/kernel/git/firmware/linux-firmware.git/)
     package (`brcm/BCM4345C0.hcd`) — the version in your package may differ
     from the camera one; check the hash before use.
- Usage: loaded in userspace by the `bluetooth_linux.go` worker (`btPatchram`)
  **before** the kernel H4 line attaches; afterwards `hci0` appears. The same
  file is already packed into the `INITRD.GZ` of the GitHub Release kit
  ([release/README.md](../release/README.md)).
- **License: unclear.** This is a proprietary Cypress/Infineon/Broadcom binary
  shipped inside the Nikon firmware; no separate redistribution terms were
  obtained. That is exactly why the file is not part of the public tree; the
  decision on its redistribution is still open.

## The Wi-Fi firmware (brcmfmac43455-sdio) — not in the tree

`brcmfmac43455-sdio.bin` and `brcmfmac43455-sdio.nikon,z50.txt` are extracted
from the stock image by the `extract_wifi.py` script
([docs/drivers.md](../docs/drivers.md), the "radio domain and Wi-Fi" section);
they are part of the `INITRD.GZ` of the GitHub Release kit. The licensing
status is the same: proprietary Cypress/Infineon/Broadcom files with no
separately obtained redistribution terms.

## Provenance

workspace: Z:\proshivka\линукс\firmware\brcm (local only) — the working copy of the extracted `BCM4345C0.hcd` (2026-11-30), not copied into the git tree
