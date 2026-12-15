# MOV playback on a Nikon Z50 running Linux

[Русский](4K-PLAYBACK.ru.md)

Camera measurements `[CAM]`. The `z50play4k` player reads MOV, uses the hardware H.264 decoder, scales with GEVG and submits frames to a display layer. Resolutions refer to the source files.

| Run and log | Decoder outputs | Presented | Playback seconds | fps |
|---|---:|---:|---:|---:|
| [4K, DSC_0002.MOV, v4w, short test](../../research-2026-12/linux3/runs/v4w/mov0.txt) | 120 | 117 | 5.488 | 21.3 |
| [4K, DSC_0002.MOV, Retro24, full file](../../research-2026-12/linux3/runs/live25/movie2.txt) | 501 | 404 | 22.795 | 17.7 |
| [1080p, DSC_0001.MOV, v4w, short test](../../research-2026-12/linux3/runs/v4w/hd.txt) | 100 | 56 | 2.234 | 25.1 |

Divide `shown` by `playing` in the [player](../../src-linux4-stageB2/userspace/cmd/z50play4k/movie.go) logs. This gives average presentation throughput excluding startup. The physical LCD refresh rate was not measured. The full pass skipped 97 of 501 frames with a maximum gap of 172 ms. Playback dropped frames from the 29.97 fps 4K source. [Test conditions and SD reads (RU)](../../research-2026-12/linux3/docs/25-RETRO-SNES-EARLY4-RU.md).

## Where 2.1 and 42.1 fps came from

The [first test](../h264-decoder-on-camera.md) on December 6–7 took about 3.74 seconds for eight 3840×2160 frames. Hardware decoded the video while the CPU polled for completion. With [CLKSEL configured](../../research-2026-12/linux3/runs/diag-08-clksel-4k.txt) and polling still in use, the eight waits took 193,657 µs (24.2 ms/frame).

In [two interrupt-driven tests](../../research-2026-12/linux3/runs/diag-12-irq-4k-and-z50play4k.txt), `submit_to_frame` summed to 190,172 and 189,944 µs for eight frames each. The calculation `8 × 1,000,000 / submit_to_frame` gives about 42.1 fps for this stage alone. It excludes MOV reads, setup, scaling and display. These runs establish no limit for other cards or versions.
