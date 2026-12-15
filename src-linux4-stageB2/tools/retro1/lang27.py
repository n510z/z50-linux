"""Build-time strings. Only the selected application runs."""
import re,base64
apps=("quick","reader","keys","media","retro")
strings={
    "Запуск WebKit…":"Starting WebKit…","Загрузка · %d%%":"Loading · %d%%",
    "Нет DNS. Откройте Apps → Wi-Fi и подключитесь к сети.":"No DNS. Open Apps → Wi-Fi to connect.",
    "Запомнить сеть на карте":"Save network on card","Сеть забыта":"Network forgotten",
    "Не удалось удалить профиль":"Could not remove profile","Ключ сохранён · Connect":"Key saved · Connect",
    "Подключено · Сеть сохранена":"Connected · Network saved",
    "Подключено · Не удалось сохранить настройки":"Connected · Could not save settings","Забыть":"Forget",
    'Звук %u/30':'Sound %u/30','Повтор':'Repeat',
    'Громкость меняется сразу':'Volume changes immediately',
    'Точно': 'Precise',
    'Обычно': 'Normal',
    'Быстро': 'Fast',
    'Клавиатура': 'Keyboard',
    'Экран': 'Display',
    'Мышь': 'Mouse',
    'Дополнительно · XFCE': 'Advanced · XFCE',
    'Ошибка • %s': 'Error • %s',
    'Запуск приложения…': 'Starting…',
    'Только обычные файлы': 'Regular files only',
    'Вверх': 'Up',
    'Карта': 'Card',
    'Домой': 'Home',
    'Скрытые': 'Hidden',
    'Папка   ›': 'Folder   ›',
    '%llu МБ': '%llu MB',
    '%llu КБ': '%llu KB',
    'Папка пуста': 'Empty folder',
    'Открыть  ›': 'Open  ›',
    'Выкл.': 'Off',
    'Обычный': 'Normal',
    'Быстрый': 'Fast',
    'Никогда': 'Never',
    '2 минуты': '2 minutes',
    '5 минут': '5 minutes',
    'Повтор клавиш X11': 'X11 key repeat',
    'Гашение экрана X11': 'X11 screen blanking',
    'Ускорение мыши X11': 'X11 mouse acceleration',
    'Применено в текущем сеансе X11': 'Applied for this X11 session',
    '‹  Назад': '‹  Back',
    'Подключение к сети и список точек доступа': 'Networks and access points',
    'Поиск устройств и сопряжение': 'Scan and pair devices',
    'Открыть управление Wi-Fi': 'Open Wi-Fi settings',
    'Открыть управление Bluetooth': 'Open Bluetooth settings',
    'Для кнопок камеры выберите скорость на главной.': 'Set camera button speed on the main page.',
    'Настройки действуют до перезагрузки.': 'These settings last until restart.',
    'Дополнительные параметры XFCE': 'Advanced XFCE settings',
    'Управление камерой': 'Camera settings',
    'Русский': 'Русский',
    'Скорость курсора': 'Pointer speed',
    'Автоповтор клавиш X11': 'X11 key repeat',
    'Включён': 'On',
    'Выключен': 'Off',
    'Изменения действуют до выключения': 'Session settings reset at shutdown',
    'Скорость изменится при следующем нажатии': 'Speed changes on the next press',
    'Язык изменится после перезапуска Linux': 'Restart Linux to apply the language',
    'Ввод': 'Enter',
    'Пробел': 'Space',
    'Вниз': 'Down',
    'Закрыть': 'Close',
    'Адрес сайта · Enter': 'Web address · Enter',
    'Откройте в WebKit': 'Open in WebKit',
    'Строки  %d': 'Lines  %d',
    'Запуск %s…': 'Launching %s…',
    'Слишком длинный запрос': 'Query too long',
    'Проверьте адрес': 'Check the address',
    'Загрузка…': 'Loading…',
    'ОК': 'OK',
    'Z50 Web · адрес сайта или поиск Google': 'Z50 Web · address or Google search',
    'Сайты в NetSurf · Google и сложные страницы в WebKit': 'NetSurf for websites · WebKit for Google and complex pages',
    'Для быстрого поиска введите запрос и нажмите ОК.': 'Enter a search and tap OK.',
    '✓ Только текст': '✓ Text only',
    'Только текст': 'Text only',
    'Страница > 512 КБ': 'Page > 512 KB',
    'Нет DNS · Wi-Fi': 'No DNS · Wi-Fi',
    'Проверьте часы и TLS': 'Check clock and TLS',
    'Сайт не ответил': 'No response',
    'Ошибка загрузки': 'Load failed',
    'NetSurf недоступен': 'NetSurf unavailable',
    'Текст и ссылки': 'Text and links',
    'Страницы с CSS': 'Pages with CSS',
    'Нет связи с плеером. Можно открыть в VLC.': 'Player offline. Try VLC.',
    'Чтение с карты… Касание покажет кнопки': 'Reading card… Tap for controls',
    'Последнее видео': 'Last video',
    'Первое видео': 'First video',
    'Нет ответа плеера. Доступен предпросмотр.': 'No response. Preview available.',
    'Конец видео': 'End of video',
    'Декодер не ответил. Доступны ключевые кадры.': 'Decoder timed out. Keyframes available.',
    'Лимит сеанса. Нажмите Смотреть для продолжения.': 'Session limit. Tap Play to continue.',
    'Видеодекодер занят.': 'Video decoder busy.',
    'Формат не поддерживается. Попробуйте VLC.': 'Unsupported format. Try VLC.',
    'Ошибка плеера. Можно открыть в VLC.': 'Playback error. Try VLC.',
    'Цвет · программное декодирование': 'Color · software decoding',
    'Предпросмотр · ключевые кадры': 'Preview · keyframes',
    'Кадры': 'Frames',
    'Цвет': 'Color',
    'Свернуть': 'Minimize',
    'Предпросмотр · медленно': 'Preview · slow',
    '|‹ Назад': '|‹ Prev',
    '−5 с': '−5 s',
    'Пауза': 'Pause',
    'Просмотр': 'Preview',
    'Смотреть': 'Play',
    '+5 с': '+5 s',
    'Далее ›|': 'Next ›|',
    'Пауза · нажмите Смотреть': 'Paused · tap Play',
    'Спуск ½': 'Shutter ½',
    'Просмотр ▶': 'Playback ▶',
    'Нет сигнала ▶. Используйте REC или Start на панели': 'No ▶ signal. Use REC or the Start button',
    'Ещё раз нажмите и отпустите ▶': 'Press and release ▶ again',
    'Нажатия различаются. Повторите настройку': 'Different keys detected. Try again',
    'Сигнал ▶ найден. Нажмите «Сохранить»': 'Found ▶. Tap Save',
    'Нет связи с вводом': 'Input unavailable',
    'Нажмите ▶ дважды. Касание отменяет обучение': 'Press ▶ twice. Tap to cancel',
    'Кнопки сохранены': 'Controls saved',
    'Не удалось сохранить раскладку': 'Could not save controls',
    'Кнопки камеры    ·    нажмите для смены действия': 'Camera buttons    ·    tap to remap',
    '▶ Заново': '▶ Retry',
    '▶ Обучить': '▶ Learn',
    'Сброс': 'Reset',
    'Назад': 'Back',
    'Сохранить': 'Save',
    'Ядро  ·  Mednafen': 'Core  ·  Mednafen',
    'Ядро  ·  Snes9x': 'Core  ·  Snes9x',
    'Кнопки': 'Controls',
    'Bluetooth  ·  открыт': 'Bluetooth  ·  open',
    'Пока нет игр. Добавьте свои файлы на карту': 'No games. Add your files to the card',
    'Здесь нет игр. Выберите другую приставку': 'No games here. Choose another console',
    'Пад   ·   Авто': 'Pad   ·   Auto',
    'Пад   ·   D': 'Pad   ·   D',
    'Пад   ·   X': 'Pad   ·   X',
    'Продолжить': 'Resume',
    'Играть': 'Play',
    'A / OK — нажать     ·     Select + Start — выход из игры': 'A / OK to select     ·     Select + Start to quit',
    'Открываю игру…': 'Opening game…',
    'Не удалось запустить игру': 'Could not start game',
    'Скрыть': 'Hide',
    'В окно': 'Window',
    'Весь экран': 'Fullscreen',
    'Игра свёрнута. Нажмите «Продолжить».': 'Game minimized. Tap Resume.',
    'Ошибка запуска Bluetooth': 'Bluetooth launch failed',
    'Сбой запуска. Журнал /run/user/1000/retro.log': 'Launch failed. See /run/user/1000/retro.log',
    'У каждого ядра свои сохранения': 'Each core has its own saves',
    'Bluetooth уже открывается…': 'Bluetooth is opening…',
    'Запуск Bluetooth…': 'Starting Bluetooth…',
    'Ошибка Bluetooth': 'Bluetooth error',
    'Открываю Bluetooth…': 'Opening Bluetooth…',
    'Устройство': 'Device',
    'Статус': 'Status',
    'Поиск': 'Scan',
    'Сопрячь': 'Pair',
    'Отключить': 'Disconnect',
    'Включаю Bluetooth…': 'Starting Bluetooth…',
    'Для нового устройства нажмите «Сопрячь».': 'Tap Pair for a new device.',
    'Подключено': 'Connected',
    'Сохранено': 'Saved',
    'Доступно': 'Available',
    'Нажмите на сохранённое устройство для подключения.': 'Tap a saved device to connect.',
    'Выберите новое устройство и нажмите «Сопрячь».': 'Select a new device and tap Pair.',
    'Подключение к ': 'Connecting to ',
}

def english(source):
    return re.sub(r'"([^"\n]*[а-яА-ЯёЁ][^"\n]*)"',lambda m:'"'+strings[m[1]]+'"',source)

labels={"Settings":"Настройки","Browser":"Браузер","Games":"Игры","Files":"Файлы","Apps":"Меню","Home":"Стол",
        "Quick settings":"Быстрые настройки","Display":"Экран","Keyboard":"Клавиатура","Mouse":"Мышь",
        "Camera controls":"Кнопки камеры","All settings":"Все настройки","Terminal":"Терминал",
        "Text browser":"Текстовый браузер","LCD video":"Видео на экране","Z50 Video":"Видео Z50",
        "VLC media player":"Плеер VLC","Thunar (full)":"Thunar (полный)"}

def russian_panel(source):
    texts={"Go":"Перейти","Keys":"Клавиши","Page process stopped. Reload to retry.":"Страница остановлена. Обновите её.",
           "Enter an HTTP or HTTPS address.":"Введите адрес HTTP или HTTPS.","Ready":"Готово",
           "Certificate verification failed. Check the camera clock and network.":"Ошибка сертификата. Проверьте часы и сеть.",
           "Network name (SSID)":"Имя сети (SSID)","WPA2 password":"Пароль WPA2","Scanning…":"Поиск…","Connecting…":"Подключение…",
           "Scan":"Поиск","Connect":"Подключить","Controller unavailable. Tap Scan to retry.":"Нет контроллера. Повторите поиск.",
           "Scanning. Put the device in pairing mode.":"Поиск. Включите режим сопряжения.",
           "Select a device first.":"Выберите устройство.","Type {code} on the Bluetooth keyboard and press Enter.":"Введите {code} на клавиатуре Bluetooth и нажмите Enter.",
           "Ключ сохранён · Connect":"Ключ сохранён · Подключить"}
    for en,ru in texts.items():
        source=source.replace('"'+en+'"','"'+ru+'"')
    return source

def localize(root,pre,mount,menu,browser):
    out=root/'runs/retro1'
    bt=(root/'tools/retro1/bluetooth.py').read_text(encoding='utf8')
    browser=browser.replace('def wifi():','def wifi(keep=False):').replace('    window.connect("destroy", Gtk.main_quit)\n    window.show_all()\n    request("scan")', '    if not keep:window.connect("destroy", Gtk.main_quit)\n    else:window.connect("destroy",lambda *_:password.set_text(""))\n    window.show_all()\n    request("scan")')
    assert 'if not keep:window.connect' in browser
    panels={'bluetooth.py':bt,'browser.py':browser}
    changes={pre+name:english(src).encode() for name,src in panels.items()}
    menu=menu.replace('popup="Клавиатура"','popup="Keyboard"')
    script='\nif [ -d home/desktop/.z50-ru ]; then\n'
    for name in (*apps,*panels):
        if name in panels:
            raw=russian_panel(panels[name]).encode()
        else:
            en=(out/name).read_bytes()
            raw=(out/(name+'-ru')).read_bytes()
            for b in (en,raw):
                if b[:5]!=b'\x7fELF\x01' or b[18:20]!=b'\x28\0':raise ValueError(name)
            if name!='retro':changes[pre+name]=en
        if name=='media':script+='if [ -x opt/z50/movie ]; then\n'
        script+="$B base64 -d >opt/z50/"+name+".ru <<'Z50_RU'\n"+base64.encodebytes(raw).decode()+"Z50_RU\n"
        script+="$B chmod 755 opt/z50/"+name+".ru && $B mv opt/z50/"+name+".ru opt/z50/"+name+"\n"
        if name=='media':script+='fi\n'
    sed=[]
    for en,ru in labels.items():
        for attr in ("label","popup"):
            for old in re.findall(attr+'=" *'+re.escape(en)+' *"',menu):
                sed.append('s|'+re.escape(old).replace('\\ ',' ').replace('\\(','(').replace('\\)',')')+'|'+old.replace(en,ru)+'|g')
    script+="$B sed -i '"+';'.join(dict.fromkeys(sed))+"' opt/z50/jwmrc\nfi\n"
    changes[pre+'mount.sh']=(mount+script).encode()
    changes[pre+'jwmrc']=menu.encode()
    return changes
