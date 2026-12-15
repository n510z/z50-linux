# L-B: каркас кадра + порядок загрузки (итог)

Исполнитель: агент L-B раунда «fast UI Linux for Nikon Z50».
Рабочая копия: `C:\tmp\z50-linux2-work\L-B`. Дизайн: REPORT-RU §3.2, §4.3, §6.1.

## 1. Damage-прямоугольники вместо полного сравнения (§4.3)

### Файлы
- НОВЫЙ `damage_ring.go` — чистая логика кольца (без syscall, есть нативный тест): `damageRingSlots=255`, `damageRingSize=4084`, `legacyDamageFile`, `damageRects`.
- НОВЫЙ `damage_ring_test.go` — тесты: legacy 4-байта, пустое кольцо, одна запись, 300 записей с закольцовыванием (lag 255 ок, lag 256 → full), перезапуск писателя, чужой seq в слоте (torn write → full), клип по экрану, записи вне экрана.
- `xdesktop_linux.go`: поля `xFrame` (было 35–48 → стало 36–51: `damageRing`, `damageBuf`, `scanFrom/scanTo/scanLimited`), `needsScan` (было 84–102 → стало 88–120), `render` (было 104–194 → стало 122–224: диапазон `from/to` вместо `0..uiHeight` и сброс `scanLimited` по завершении прохода), открытие damage-файла (было 532 → стало 707–712).

### Формат файла (КОНТРАКТ с писателем; писателя меняет L-C в `desktop/input.py` → zinput)
- Файл тот же: `/run/user/1000/damage` (в Go: `xRuntime + "/damage"`, открывается после input-ready, `xdesktop_linux.go`).
- Смещение 0: `u32 LE head` — монотонный номер последней записи, 0 = пусто. Старый Go-читатель видит растущий счётчик — старое поведение не ломается.
- Кольцо 255 записей по 16 байт: запись с номером `seq` лежит по смещению `4 + 16*((seq-1) mod 255)`; поля `u32 seq, u16 x, u16 y, u16 w, u16 h, u16 pad, u16 pad`, всё little-endian.
- ИТОГОВЫЙ РАЗМЕР ФАЙЛА: `4 + 255*16 = 4084` байт. В задании указано «4100» — арифметически для 255 слотов получается 4084; читатель написан устойчиво к обоим (размер проверяется по факту чтения, записи за пределами файла → full scan). Писатель должен писать запись сначала, `head` — последним.
- Писатель обязан создать файл финального размера ДО `input-ready` и не переименовывать его после (Go держит открытый inode; порядок открытия уже верный — дизайн §4.3, строка 286).

### Поведение Go
- Если файл 4 байта (`legacyDamageFile`) — старое поведение: любое изменение head → полный проход. Флаг `damageRing` вычисляется один раз при открытии файла по размеру (файл растёт 4→4084 только у нового писателя, а Go открывает после input-ready).
- Если файл больше 4 байт: читается `head`; при `head > f.generation` читается кольцо (один буфер `damageBuf` 4084 Б, переиспользуется), записи `lastSeen+1..head` объединяются в один прямоугольник (clip по экрану); диапазон строк сравнения/кодирования в `render` ограничивается строками объединения (`scanFrom/scanTo/scanLimited`) вместо `0..uiHeight`. Границы курсора обрабатываются как раньше через `cursorDirty` (span.Overlaps) — отдельного расширения union не нужно.
- Потери: `head-lastSeen > 255`, `head < lastSeen` (перезапуск писателя), чужой `seq` в слоте (полупись/порча), усечённый файл → полный скан. 350-мс полный sweep и флаг `first` сохранены без изменений.
- `scanFrom/scanTo` переживают прерванный по бюджету проход: gui вызывает `needsScan` только при `nextRow == 0` (условие уже было в `main_linux.go:391`), поэтому новый диапазон просто заменяет завершённый.

### Почему безопасно
- При legacy-файле поведение побайтно совпадает со старым (проверяется тестом TestLegacyDamageFile + стенд QEMU, где input.py пока пишет 4 байта).
- Ошибочные случаи деградируют к полному скану, никогда — к пропуску обновления; 350-мс sweep страхует всё.
- Логика разбора — чистая функция, покрыта юнит-тестами.

## 2. Порядок загрузки: маунт до проверки (§3.2)

### Файлы
- `xdesktop_linux.go`: `startXDesktop` (было 356–557 → стало 540–737), новые `imageCheck` (384), `(*imageCheck).verify` (396–460), `writeVerifyFailed` (462–475), `mediaLayer` (477–518), `memMonitor` (520–538).
- `desktop/mount.sh`: tmpfs upper 192m → 32m (было строка 8 → стало 8–10, с комментарием).

### Новый порядок
1. `go memMonitor()` — см. п.4.
2. Дождаться base (как раньше: `/run/z50-log/DESK93.SFS`, `/dev/vda` при `z50.desktop_test=1`, fallback на сборку 5 частей `X<HEX>.000` в tmpfs — ветка сохранена).
3. Прочитать суперблок (12 байт), выставить часы по `mkfs_time` — теперь с проверкой магии squashfs `hsqs` (часы раньше ставились по уже проверенному образу; теперь до проверки, поэтому добавлена проверка магии).
4. `mediaLayer()`: если на карте есть `/run/z50-log/MEDIA93.SFS` и его размер равен `media.bytes` — берём файл прямо с карты; иначе ждём до 30 с (появление файла нужного размера или частей `M<HEX>.000`); при наличии частей — сборка в tmpfs как раньше (fallback не удалён); если нет ни того ни другого — журнал `stage=desktop.media-absent` и старт БЕЗ apps-слоя (mount.sh при отсутствии второго аргумента сам использует `/etc/z50-desktop/apps.sfs` из initramfs, если тот есть).
5. `sh mount.sh DESK93.SFS MEDIA93.SFS` — оба squashfs прямо с карты.
6. Старт desktop-session, затем `go base.verify("base", boot)` и `go media.verify("media", boot)`.
7. Проверка (`verify`): те же хеши 1 МиБ-блоков из `image.blocks`/`media.blocks` (или SHA-256 всего файла, если блок-индекса нет), после каждого блока пауза 4 мс (~20–25 % duty по карте). Несовпадение: журнал `stage=desktop.verify-failed layer=… block=…` + файл-маркер `/run/z50-x/verify-failed` (внутри — layer/block/error) — рабочий стол продолжает работать. Успех: `stage=desktop.image-verified layer=…`.
- Баннер на экране рисует камера-меню рендерер (не мой файл) — реализован только маркер-хук; предложение см. п. «Предложения».

### Что НЕ тронуто (важно для стенда)
- Режим `z50.desktop_test=1` (`/dev/vda`) работает как раньше: тот же путь ожидания/открытия, media по-прежнему собирается из пяти частей (стенд отдаёт их по HTTP — этот путь не изменён; добавлено лишь ожидание до 30 с, если частей ещё нет, и деградация «без apps» вместо жёсткого падения загрузки — сегодня в этой ситуации загрузка падала).
- Ветка сборки base из частей (старые карты) — сохранена, проверка внутри сборки синхронная, как раньше.
- Ветка SHA-256 всего файла при отсутствии block-индекса — сохранена (в paced-виде).

### tmpfs 192→32 м
- Подтверждено по коду: в upper живут только: `/home/desktop` (временный на этот бут, мелочь из bluetooth-store.sh), `/run/user/1000` (Xvfb fbdir ≈1,4 МиБ, pointer-FIFO, web-cache браузера, lock-файлы), настройки, .desktop-файлы, реестр GStreamer. Единственный потенциально большой потребитель — web-cache WebKit в XDG_RUNTIME_DIR (launch.sh: `XDG_CACHE_HOME=$XDG_RUNTIME_DIR/web-cache`); размера он не ограничен нигде — риск записан в «Предложения» (владелец L-C). Дизайн §3.2(в) принимает 32 МБ.

### Почему безопасно
- Контракт сборки комплекта подтверждён по [`Z:\proshivka\linux2\build\build_linux2.py`](../../research-2026-12/linux2-r103/build/build_linux2.py): `--media-single` кладёт `MEDIA93.SFS` (байт-в-байт конкатенация частей, те же `media.sha256`/`media.bytes`/`media.blocks` в initramfs).
- При любом отказе проверки загрузка не останавливается (маркер+лог), при отсутствии медиа — деградация «без apps» вместо `stage=desktop.failed`.
- Ход загрузки по этапам журналируется прежними ключами (`desktop.base-open`, `desktop.mount-ready`, `desktop.x11-ready`) + новые (`desktop.media-absent`, `desktop.verify-failed`, `image-verified layer=…`).

## 3. Консольные команды sh/user (§6.1)

### Файл
- `debugshell_linux.go`: два case рядом с peek/poke (было: peek/poke 204–209, switch 116–268 → стало: `sh` 211–222, `user` 223–241, `printShellOutput` 300–312), help дополнен (123), импорт `context`.

- `sh COMMAND` — одна строка `/bin/busybox sh -c …` в initramfs-корне от root, таймаут 10 с.
- `user COMMAND` — одна строка в desktop-корне как uid 1000: `/bin/busybox chroot /run/z50-x/root /usr/bin/setpriv --reuid=1000 --regid=1000 --clear-groups /bin/sh -c …`, окружение PATH/HOME/USER/DISPLAY=:0/XDG_RUNTIME_DIR/LANG, таймаут 20 с.
- Вывод: CombinedOutput, обрезка 32 КиБ, `[timeout …]` / `[err]`.
- Замечание по безопасности: это отладочные команды USB-консоли; консоль и так умеет write/poke (запись файлов и памяти) — новая модель угроз не появляется. `xRoot` виден PID 1 (pivotDesktop переносит только child). Таймаут обязателен: usbShell однопоточен.

## 4. Монитор памяти

- `memMonitor()` в `xdesktop_linux.go`, запускается goroutine'ой в начале `startXDesktop` (старт на каждом буте, до проверки метаданных): раз в 10 с `stage=mem MemAvailable=<kB> Committed_AS=<kB>` из `/proc/meminfo` в загрузочный журнал.

## 5. Проверки (все выполнены, факты)

- `gofmt -l` по всем моим go-файлам — пусто (SDK go1.24.4).
- Нативные юнит-тесты `go test damage_ring.go damage_ring_test.go` — PASS (6 тестов, go1.24.4 windows/amd64).
- `sh -n desktop/mount.sh` — OK (Git Bash).
- Кросс-сборка: `GOOS=linux GOARCH=arm GOARM=7,softfloat CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o …/init .` — успех, результат `C:\tmp\z50-linux2-work\L-B-out\init` — «ELF 32-bit LSB executable, ARM, EABI5, statically linked, stripped» (8,1 МиБ).
  - ВАЖНО про инструментарий: срезанный SDK `buildenv\z50-go-sdk\go` НЕ содержит файлов std (`crypto/pbkdf2`, `encoding/hex`, `image/jpeg`, `net`, `net/http` и др.) — предписанная команда сборки падает на НЕТРОНУТОМ дереве теми же ошибками (проверено: первая попытка сборки до правок дала ошибки в `wifi_client_linux.go`, `video_plane_linux.go`, `main_linux.go`, которые я не трогал). Официальный сборщик комплекта [`Z:\proshivka\linux2\build\build_linux2.py`](../../research-2026-12/linux2-r103/build/build_linux2.py) в этом случае распаковывает ПОЛНЫЙ SDK из `buildenv\z50-go-sdk\go.zip`; я сделал так же (в `C:\tmp\z50-linux2-work\L-B-tools\gosdk`, Go 1.24.4) — сборка прошла.
- Тест-бинарник пакета для linux/arm (`go test -c -o …/init.test .`) — собирается: мои правки и существующий `xdesktop_linux_test.go` типобезопасны для целевой платформы. Сами тесты `xdesktop_linux_test.go` требуют linux (`syscall.Mmap`, камера) — нативно на Windows не запускались.
- В QEMU и на камере НИЧЕГО не запускалось и не проверялось (запрещено задачей).

## 6. Поставленные файлы (`Z:\proshivka\linux2\work\L-B\deliver\`)

- `xdesktop_linux.go` (изменён)
- `xdesktop_linux_test.go` (без изменений — копия для полноты)
- `damage_ring.go` (новый)
- `damage_ring_test.go` (новый)
- `debugshell_linux.go` (изменён)
- `desktop/mount.sh` (изменён)

## 7. Предложения в файлы, которыми я не владею (с точным кодом)

### 7.1. Писатель damage-кольца (`desktop/input.py`, L-C)
В `watch_damage()` (сейчас: truncate(4) + `struct.pack_into("<I", counter, 0, generation)`):

```python
    runtime = Path(os.environ["XDG_RUNTIME_DIR"])
    with (runtime / "damage.tmp").open("w+b") as f:
        f.truncate(4 + 16 * 255)  # head + 255 records of 16 bytes
        with mmap.mmap(f.fileno(), 4 + 16 * 255) as counter:
            (runtime / "damage.tmp").replace(runtime / "damage")
            generation = 0
            while True:
                x11.XNextEvent(display, c.byref(event))
                if c.cast(event, c.POINTER(c.c_int))[0] == event_base.value:
                    damage.XDamageSubtract(display, handle, 0, 0)
                    x11.XSync(display, 0)
                    # union of the event area with the pending one, clipped to 720x480
                    ev = c.cast(event, DamageEvent)
                    x0, y0 = max(ev.x, 0), max(ev.y, 0)
                    x1, y1 = min(ev.x + ev.width, 720), min(ev.y + ev.height, 480)
                    if x1 > x0 and y1 > y0:
                        ...слить с pending и упаковать pending в слот...
                    generation = (generation + 1) & 0xffffffff
                    slot = 4 + 16 * ((generation - 1) % 255)
                    struct.pack_into("<IHHHHHH", counter, slot, generation, x0, y0, x1 - x0, y1 - y0, 0, 0)
                    struct.pack_into("<I", counter, 0, generation)  # head last
```
Где DamageEvent:
```python
class DamageEvent(c.Structure):
    _fields_ = [("type", c.c_int), ("serial", c.c_ulong), ("send_event", c.c_int),
                ("display", c.c_void_p), ("damage", c.c_ulong), ("drawable", c.c_ulong),
                ("x", c.c_int), ("y", c.c_int), ("width", c.c_int), ("height", c.c_int),
                ("timestamp", c.c_int)]
```
Требования контракта: писать запись 16 Б потом `head`; создавать файл 4084 Б до `input-ready`; не переименовывать файл после; объединять события до записи (или писать по событию — читатель сам объединяет). Если XDamage приходит без координат (BadRect), писать полный экран 0,0,720,480 — читатель поймёт.

### 7.2. Баннер верификации (`menu_render_linux.go`, вне этого раунда)
Минимальный хук (рисовать плашку, если маркер есть):
```go
// in menuRenderer.render, after the page lines:
if _, err := os.Stat("/run/z50-x/verify-failed"); err == nil {
    panelLine(s, "Card data not verified", ink)  // тем же label(), что у страницы
}
```
Точный вид/место — на усмотрение владельца рендерера; маркер уже пишет init.

### 7.3. Ограничение web-cache (`desktop/launch.sh`, L-C)
Единственный неограниченный потребитель upper-tmpfs (32 МБ) — `XDG_CACHE_HOME=$XDG_RUNTIME_DIR/web-cache`. Предложение: периодически (при запуске браузера) `find … -size +… -delete` или `du -sh` с очисткой при > 16 МБ; либо оставить 192m, если браузер — главный сценарий.

## 8. Не проверено (честно)

- Ничего не запускалось в QEMU и на камере: поведение damage-кольца с реальным писателем, время загрузки, деградация при битом блоке, видимость баннера, поведение `user` при отсутствии `/run/z50-x/root`, влияние пауз 4 мс на ощущение X-фазы.
- Формат 4100 vs 4084: читатель допускает оба, но писатель должен использовать 4084 (= 4+255×16).
- `sh -n` проверяет только синтаксис mount.sh, не логику маунта.
