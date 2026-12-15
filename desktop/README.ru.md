# desktop — X-десктоп на камере

[English version](README.md)

Слой «полноценного рабочего стола» для комплектов r9x+: `INITRD.GZ` несёт
минимальный Debian armel (soft-float!), а `DESK93.SFS` — squashfs с X-стеком
(Xvfb + JWM), который `/init` монтирует при наличии. Проверено **только в
QEMU** (r93–r99); на камеру вывозился лишь базовый уровень (интернет и локальное
видео подтверждены, `out/camera-runs/r100-*`). В прогоне камеры 2026-12-07 02:41 прежний init
r102 дошёл до `desktop.x11-ready` (ядро с драйвером декодера, рабочий стол с карты); сам
комплект r103-ui на камере не принимался. Изменения r103 и числа
стенда — [docs/ui-kit-r103.ru.md](../docs/ui-kit-r103.ru.md); почему стол медленный
и как измерять, чтобы не обмануться, — [docs/theories.ru.md](../docs/theories.ru.md).

| Файл | Назначение |
|---|---|
| [`build-rootfs.sh`](build-rootfs.sh) | сборка базового Debian armel rootfs |
| [`build-app-layer.sh`](build-app-layer.sh) | сборка слоя приложений (`DESK93.SFS`) |
| [`mount.sh`](mount.sh) | монтирование слоёв; в r103 — базовый и медиа-слой прямо с карты, верхний tmpfs 32 МиБ |
| [`session.sh`](session.sh) | сеанс X; в r103 — `GTK_CSD=0` (рамки рисует JWM), один процесс ввода, предзапуск «Настроек», фоновый прогрев |
| [`launch.sh`](launch.sh) | автозапуск программ; в r103 — подменю «Настроек», поиск окна каждые 0,2 с, метка `last-launch` |
| `jwmrc` | меню JWM; в r103 — подменю «Настроек» с прямыми пунктами (Display, Keyboard, Mouse); рамки окон рисует JWM |
| [`input.py`](input.py) | ввод с USB-HID; в r103 — кольцо прямоугольников XDamage (DeltaRectangles), короткий клик 5+15 мс, метка `last-input` |
| [`focus.py`](focus.py), [`hid_reports.py`](hid_reports.py), [`hid_smoke.py`](hid_smoke.py), [`home_smoke.py`](home_smoke.py) | фокус окон, отчёты HID, смоук-тесты десктопа |
| [`prewarm.py`](prewarm.py) | фоновый прогрев кэша страниц (r103): ~125 МиБ — шрифты, иконки, GTK, WebKit — кусками 1 МиБ в окнах простоя |
| [`h264_feed.py`](h264_feed.py) | готовит тестовый битстрим `HC06TEST.264` из первых восьми access units штатного фильма (докстринг в файле) |
| [`bluetooth.py`](bluetooth.py), [`bluetooth-store.sh`](bluetooth-store.sh), `bt-bus.conf` | bluetoothd/D-Bus-агент спаривания HID |
| [`browser.py`](browser.py), [`test_browser_arm.py`](test_browser_arm.py) | WebKit-браузер на кадре Xvfb; тесты под ARM |
| [`youtube.py`](youtube.py), [`pack_youtube.py`](pack_youtube.py), [`lcd_video.py`](lcd_video.py), [`video_timing.py`](video_timing.py) | YouTube-слой (yt-dlp/Invidious + mpv), вывод видео на ЖК-сканаут, тайминги |
| [`vlc_smoke.py`](vlc_smoke.py), [`web_video_smoke.py`](web_video_smoke.py), [`smoke.py`](smoke.py) | проверки VLC и видео в браузере |
| [`wallpaper.jpg`](wallpaper.jpg) | обои рабочего стола |

![Обои рабочего стола (`wallpaper.jpg`): средневековый воин с мечом и щитом. Этот JPEG слой десктопа показывает как splash-заставку — на камере это первый кадр на ЖК до подъёма X (хронология r98 — в z50-cpu-perf).](wallpaper.jpg)

Фотография обоев публикуется вместе с репозиторием по решению сопровождающих проекта
(2026-12-06), на условиях лицензии репозитория. Чтобы поставить свою картинку, положите
на её место любой JPEG 720×480 — сценарии сборки и код десктопа читают файл по имени.

Квирка ABI: всё собирается **armel soft-float** — VFP/NEON в кремнии нет,
armhf не исполняется. Оценки производительности и вердикт по браузерам —
[docs/roadmap.ru.md](../docs/roadmap.ru.md) §5; сборка комплектов —
[docs/build.ru.md](../docs/build.ru.md) §2.

## Первоисточники

workspace: [`линукс/desktop`](https://github.com/n510z/z50-open-gate/tree/main/collection/workspace-archive/linux-r1-r102/desktop) — исходная папка слоя десктопа комплектов r93–r102 (2026-12-04 — 2026-12-05); в репозиторий скопированы сценарии и конфиги, рабочие каталоги сборки (`debian-armel/`) не входят
workspace: [`linux2/src/desktop`](../research-2026-12/linux2-r103/src/desktop/) — слой рабочего стола r103-ui (2026-12-06 — 2026-12-07)
