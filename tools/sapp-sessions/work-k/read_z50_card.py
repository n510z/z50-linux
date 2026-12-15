"""Read the Z50 Linux boot journals from the card root and print a report (Python standard library only).

python read_z50_card.py E:\\        -> prints the report, writes E:\\Z50REPORT.TXT and E:\\KERNLOG.TXT

BOOTLOG.BIN - one 512-byte sector written by the SAPP loader (linux-r1) at every step.
KERNLOG.BIN - 512 sectors written by the Linux kernel itself (z50-stages.c, card console): sector 0
              status header, sectors 1..510 a ring of console text (480 bytes each), trailer at +480;
              linux-r2: the last sector is the early-mark record of the loader's boot-mark service
              (z50_service.py): decompressor, head.S and early C marks, exceptions.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import klog_v2  # noqa: E402
import z50_service  # noqa: E402

LOADER = {
    0: 'Журнал загрузчика не тронут: SAPP не дошёл до записи (или запуск не через Playback+Menu+OK).',
    0x20: 'Загрузчик Linux работает, журнал на карте пишется. Дальше: проверка окна DDR.',
    0x21: 'Окно DDR 0xA0000000-0xDFFFFFFF отвечает. Дальше: чтение ZIMAGE.',
    0x80: 'Открывается ZIMAGE.', 0x81: 'ZIMAGE прочитан целиком, считается CRC32.',
    0x82: 'ZIMAGE: CRC32 совпал. Дальше Z50.DTB.',
    0x84: 'Открывается Z50.DTB.', 0x85: 'Z50.DTB прочитан, считается CRC32.',
    0x86: 'Z50.DTB: CRC32 совпал. Дальше INITRD.GZ.',
    0x88: 'Открывается INITRD.GZ.', 0x89: 'INITRD.GZ прочитан, считается CRC32.',
    0x8a: 'INITRD.GZ: CRC32 совпал. Дальше поиск KERNLOG.BIN.',
    0x8c: 'KERNLOG.BIN найден и непрерывен: ядру передан адрес для журнала.',
    0x8d: 'KERNLOG.BIN не годится (нет файла / не непрерывен): Linux пойдёт без журнала на карте.',
    0x90: 'Все файлы в памяти. Дальше: остановка служб загрузчика.',
    0x91: 'Таймер и GIC загрузчика остановлены.',
    0x92: 'Последняя запись перед прыжком в ядро Linux (r0=0, r1=~0, r2=DTB). Дальше — журнал ядра.',
    0x93: 'Служба ранних меток для ядра установлена и проверена записью на карту; прыжок в ядро Linux.',
    0xee: 'ОШИБКА загрузчика: см. поля ниже. Linux не запускался.',
}
ERRORS = {9: 'файл не открылся (нет на карте?)', 10: 'ошибка чтения или файл короче ожидаемого',
          11: 'файл длиннее ожидаемого (не тот файл)', 12: 'CRC32 не совпал (файл повреждён или не той сборки)',
          13: 'окно DDR не отвечает'}
FILE_OF = {0x80: 'ZIMAGE', 0x84: 'Z50.DTB', 0x88: 'INITRD.GZ'}
NONCE = struct.pack('<4I', 0xc7461e9a, 0x40d258b3, 0xb9a17562, 0x8ec034df)
KNONCE = struct.pack('<4I', 0x5a3c9e21, 0x0b7d4f66, 0xd2e81a93, 0x6c45b0f7)
KERNEL_MARKS = {3: 'ядро разобрало командную строку (setup_arch, ранний этап)', 4: 'setup_arch завершён (память, страницы)',
                5: 'init_IRQ вернулся (GIC)', 6: 'time_init вернулся (таймер)', 7: 'ядро запускает /init'}


def loader_report(data):
    out = []
    if len(data) != 512 or data[-16:] != NONCE:
        return ['BOOTLOG.BIN: не тот файл или повреждён.']
    w = struct.unpack('<16I', data[:64])
    if w[1] and sum(w) & 0xffffffff:
        out.append('BOOTLOG.BIN: контрольная сумма не сошлась (запись оборвалась) — данные ниже под вопросом.')
    stage = w[1]
    out.append(f'Загрузчик: последняя отметка 0x{stage:02x} — {LOADER.get(stage, "неизвестная отметка")}')
    out.append(f'  SCTLR=0x{w[2]:08x} CNTFRQ={w[3]} Гц CPSR=0x{w[4]:08x} CBAR=0x{w[5]:08x} счётчик=0x{w[14]:08x}')
    if stage == 0xee or 0x80 <= stage <= 0x8a:
        f = FILE_OF.get(w[10] & ~3, '?')
        out.append(f'  файл {f}: прочитано {w[11]} байт, CRC32 0x{w[12]:08x}, код ROM/деталь 0x{w[13]:08x}')
    if stage in (0x8c, 0x8d):
        out.append(f'  KERNLOG.BIN: первый сектор {w[10]}, секторов по порядку {w[11]}, сбой порядка {w[12]}, '
                   f'аргумент SD 0x{w[13]:08x}')
    return out


def early_report(data):
    if len(data) < 1024:
        return []
    lines, _ = z50_service.decode_record(data[-512:])
    return lines or ['Ранних меток ядра нет (сектор службы не тронут: загрузчик r1 или служба не ставилась).']


def kernel_report(data):
    if len(data) < 1024:
        return ['KERNLOG.BIN: нет файла.'], ''
    sectors = [data[i:i + 512] for i in range(0, len(data), 512)]
    head, fields, text, boot = klog_v2.decode(sectors)
    if head is None:
        return ['Ядро Linux в журнал на карте не писало (заготовка не тронута). '
                'Смотрите отметку загрузчика: если она 0x92 — ядро получило управление, но остановилось '
                'до разбора командной строки (декомпрессор или самый вход в ядро; тут поможет только диод: '
                'пульсы 1 и 2). Если отметка 0x8d — загрузчик не передал ядру журнал.'], ''
    stage = int(fields.get('stage', '0'), 0)
    what = 'PANIC (см. конец журнала)' if stage & 0x100 else KERNEL_MARKS.get(stage, f'отметка {stage}')
    out = [f'Ядро Linux: последняя отметка этапа — {what}; в журнале {len(text)} символов, '
           f'ошибок записи на карту {fields.get("errors")}, оборотов кольца {fields.get("wraps")}.']
    for line in text.splitlines():
        if 'stage=' in line or 'Kernel panic' in line or 'z50-init' in line:
            out.append('  ' + line.strip())
    tail = [l for l in text.splitlines() if l.strip()][-5:]
    out.append('Последние строки журнала (здесь ядро было последним, когда писало):')
    out += ['  ' + l for l in tail]
    return out, text


def main(root):
    root = Path(root)
    report = ['Отчёт о запуске Linux на Z50', '']
    boot = root / 'BOOTLOG.BIN'
    report += loader_report(boot.read_bytes()) if boot.exists() else ['BOOTLOG.BIN: нет файла.']
    report.append('')
    klog = root / 'KERNLOG.BIN'
    kdata = klog.read_bytes() if klog.exists() else b''
    report += early_report(kdata)
    report.append('')
    lines, text = kernel_report(kdata)
    report += lines
    if text:
        (root / 'KERNLOG.TXT').write_text(text, encoding='utf-8')
        report.append(f'Полный журнал ядра: {root / "KERNLOG.TXT"}')
    body = '\n'.join(report) + '\n'
    (root / 'Z50REPORT.TXT').write_text(body, encoding='utf-8')
    sys.stdout.buffer.write(body.encode('utf-8'))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
