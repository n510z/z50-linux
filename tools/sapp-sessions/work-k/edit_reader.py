p = r'%USERPROFILE%\AppData\Local\Temp\claude\88b31bbebdeb2369\8f7ba43e-ccce-40ee-af40-24d125673a68\scratchpad\k\read_z50_card.py'
s = open(p, encoding='utf-8').read()


def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80])
    s = s.replace(a, b)


sub('''KERNLOG.BIN - 512 sectors written by the Linux kernel itself (z50-stages.c, card console): sector 0
              status header, sectors 1.. a ring of console text (480 bytes each), trailer at +480.
"""''', '''KERNLOG.BIN - 512 sectors written by the Linux kernel itself (z50-stages.c, card console): sector 0
              status header, sectors 1..510 a ring of console text (480 bytes each), trailer at +480;
              linux-r2: the last sector is the early-mark record of the loader's boot-mark service
              (z50_service.py): decompressor, head.S and early C marks, exceptions.
"""''')
sub('import klog_v2  # noqa: E402\n', 'import klog_v2  # noqa: E402\nimport z50_service  # noqa: E402\n')
sub("""    0x92: 'Последняя запись перед прыжком в ядро Linux (r0=0, r1=~0, r2=DTB). Дальше — журнал ядра.',""",
    """    0x92: 'Последняя запись перед прыжком в ядро Linux (r0=0, r1=~0, r2=DTB). Дальше — журнал ядра.',
    0x93: 'Служба ранних меток для ядра установлена и проверена записью на карту; прыжок в ядро Linux.',""")
sub('''def kernel_report(data):
    if len(data) < 1024:
        return ['KERNLOG.BIN: нет файла.'], ''
    sectors = [data[i:i + 512] for i in range(0, len(data), 512)]
    head, fields, text, boot = klog_v2.decode(sectors)''', '''def early_report(data):
    if len(data) < 1024:
        return []
    lines, _ = z50_service.decode_record(data[-512:])
    return lines or ['Ранних меток ядра нет (сектор службы не тронут: загрузчик r1 или служба не ставилась).']


def kernel_report(data):
    if len(data) < 1024:
        return ['KERNLOG.BIN: нет файла.'], ''
    sectors = [data[i:i + 512] for i in range(0, len(data), 512)]
    head, fields, text, boot = klog_v2.decode(sectors)''')
sub('''    klog = root / 'KERNLOG.BIN'
    lines, text = kernel_report(klog.read_bytes() if klog.exists() else b'')''', '''    klog = root / 'KERNLOG.BIN'
    kdata = klog.read_bytes() if klog.exists() else b''
    report += early_report(kdata)
    report.append('')
    lines, text = kernel_report(kdata)''')
open(p, 'w', encoding='utf-8', newline='\n').write(s)
import shutil
shutil.copyfile(p, r'Z:\proshivka\линукс\sapp\read_z50_card.py')
print('ok')
