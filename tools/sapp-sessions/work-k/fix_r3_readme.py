p = r'Z:\proshivka\линукс\out\linux-r3\README-RU.md'
s = open(p, encoding='utf-8').read()
bad = s[s.index('```powershell\n'):]
good = ('```powershell\n'
        r'powershell -ExecutionPolicy Bypass -File Z:\proshivka\линукс\out\linux-r3\prepare-card.ps1 -CardRoot E:\ '.rstrip()
        + '\n```\n\n## Запуск\n\n'
        '1. Карту в камеру, камера выключена.\n'
        '2. Зажать **Playback + Menu + OK** и включить камеру.\n'
        '3. Ничего не нажимать **5 минут**.\n'
        '4. Выключить камеру (не выключается — вынуть батарею), карту в ПК.\n\n'
        'Скажи «карта в ПК» — прочитаю сам. Или: `'
        + r'python Z:\proshivka\линукс\sapp\read_z50_card.py E:\ '.rstrip() + '`\n')
s = s.replace(bad, good)
open(p, 'w', encoding='utf-8', newline='\n').write(s)
print(s[-700:])
