# x264 с ограничением вертикальных векторов для Z50

Аппаратный декодер Z50 читает опорные строки только в окне ±1 ряд макроблоков
(см. [docs/04-EXPERIMENT-LOG-AND-LESSONS-RU.md](../../docs/04-EXPERIMENT-LOG-AND-LESSONS-RU.md), «ПРИЧИНА ПОЛОС НА ЦИФРАХ»).
Обычный x264 не даёт поставить mvrange меньше 32, поэтому сделан патч.

- `z50-mvy.patch`: патч к x264-master (code.videolan.org, снапшот 2026-12-11),
  файлы encoder/analyse.c и encoder/me.c. Переменная окружения `X264_MVY=N`
  ограничивает вертикальный вектор ±N px (жёстко, после hpel-шага). Без неё x264 обычный.
- `x264-z50.exe`: сборка MSYS2 mingw64, `--disable-asm` (≈22 fps на 4K veryfast).
  Ввод только raw/y4m, поэтому пайп из ffmpeg.

Безопасная граница: |mvy| ≤ 12 px (по расчёту окна допустимо −14…+13 px).
Проверка: `python -I tools/mvspan.py clip.264` должна дать up2+ = 0 и down2+ = 0.

Кодирование тестового ролика (PowerShell):

```
$env:X264_MVY='12'
cmd /c "ffmpeg -loglevel error -i IN.264 -f rawvideo -pix_fmt yuvj420p - | x264-z50.exe --input-res 3840x2160 --fps 30 --input-csp i420 --input-range pc --range pc --preset veryfast --crf 24 --profile high --level 5.1 --no-cabac --bframes 0 --ref 1 --keyint 10000 --no-scenecut --aud --slices 1 --weightp 0 --cqm jvt -o OUT.264 -"
```