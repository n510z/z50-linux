# RETRO3 · 16 December 2026 recheck

[Русский](README.ru.md) · [Log excerpts](QEMU-DEFAULT.log) · [Original runs](../20261216-005907)

[build_retro3.py](../../../build_retro3.py) rebuilt the menu, FCEUmm and PicoDrive using the published 33B.2 base. MD-ARM-PASS, NES-ARM-PASS, EARLY2-INITRD-PASS and RETRO3-CARD-PASS 11/11 succeeded. Restore mode also passed all 11 checks. The comparison uses the content of each file. Packaging timestamps affect the ZIP hash.

## First run with --qemu

The standard [test_retro3.py](../../../src-linux4-stageB2/tools/test_retro3.py) ran inside a Windows VM. The ARM guest uses LCD and PCM sinks and a test HOME95.IMG profile. The rates describe this run. Physical Z50 performance may differ.

| Measurement | Result |
|---|---|
| MOV | 61,600 samples received, 61,446 nonzero |
| NES | The retro-mode file was missing after the fixed 6-second wait. Unpacking completed and FCEUmm started later. Two intervals totalling 10.027 s recorded 365 game ticks (36.4/s) and 228 frames sent (22.7/s). The PCM sink received 99,830 samples, 99,030 nonzero |
| SNES PAL | Mode 4. The PCM sink received 252,648 samples, 252,620 nonzero. The last interval logged dropped=453. The end of this run overlapped with another QEMU process starting |

The guest reached RETRO-END. The host failed the NES MODE=4 assertion. SNES also violated the zero-drop criterion. The automatic NTSC run was skipped after the failure. Historical NTSC data remains in a separate folder.

## Retry with a readiness wait

[Timing changes](qemu-wait.patch) and [retry excerpts](QEMU-RETRY.log). The same ZIP ran in a separate lab copy. The test waited up to 40 s for a nonempty retro-mode file, extended the MOV wait from 7 to 14 s and the overall timeout from 370 to 710 s. The assertions were unchanged.

The Z50 NES window was open at the mode check and MODE=4 was observed. The fixed delay in the first run was premature. The full suite still fell short. MOV delivered 8,469 samples (8,448 nonzero) against the required minimum of 60,000. This harness does not measure a physical speaker.

| Retry | Game logic over five windows | Frames sent | PCM samples |
|---|---|---|---|
| NES | 872 in 25.137 s (34.7/s) | 559 (22.2/s) | 236,930, of which 236,130 nonzero |
| SNES PAL | 983 in 25.212 s (39.0/s) | 150 (5.9/s), static image | 349,126, of which 349,082 nonzero |

Both fast cores reached MODE=4 and reported dropped=0 in all five windows. Only one image change occurred in the first 100 SNES packets. This synthetic test rarely sends duplicate frames. Its frame rate cannot predict real gameplay.
