## Nikon Z50 • Linux 6.1.176 + RETRO3

**[Скачать полный комплект для SD-карты / Download the complete SD kit](https://github.com/n510z/z50-linux/releases/download/retro3-33b2/Z50-Linux-33B2-RETRO3-desktop.zip)** · [Видео с 00:22 / Boot demo](https://youtu.be/uACvmyoeXV8?t=22)

### Русский

Сборка `20261216-005907` для Nikon Z50. В ZIP 11 файлов, включая рабочий стол и медиаслой. Отдельные обновления SEGA и SEGA2 не требуются. Для использования готового комплекта компиляция не нужна.

1. Скачайте **Z50-Linux-33B2-RETRO3-desktop.zip** и **ZIP-SHA256.txt**. Проверьте архив командой `Get-FileHash .\Z50-Linux-33B2-RETRO3-desktop.zip` и сравните результат с ZIP-SHA256.txt.
2. Используйте отдельную SD-карту, подготовленную в камере. Сохраните её содержимое на ПК. Распакуйте архив на компьютере и скопируйте содержимое в корень карты с сохранением папки RETRO. Скопируйте SAPP.BIN последним. Проверьте 11 файлов по SHA256.txt и безопасно извлеките карту.
3. Вставьте карту в выключенную Z50. Зажмите **▶ (просмотр) + MENU + OK** и включите питание, удерживая кнопки. Дождитесь рабочего стола.
4. Для возврата к съёмке сохраните работу, выключите камеру, дождитесь завершения записи на карту и включите камеру без кнопок.

Для NES выберите FCEUmm, для SNES — Snes9x, для Sega Mega Drive — PicoDrive. Свои игры поместите в ROMS/NES, ROMS/SNES и ROMS/SEGA соответственно. Выход из игры — удерживать Select + Start. Игры в комплект не входят.

**Экспериментальная версия.** Все 11 файлов проверены по SHA-256. В исходном тесте QEMU у PicoDrive было 59,46 такта логики/с и 38,5 отправленных кадров/с. На другом стенде результаты отличались, проверка звука MOV при повторе не прошла. Полная холодная загрузка этой сборки, скорость игр и звук на физической Z50 требуют проверки.

### English

The complete 11-file desktop kit includes the SEGA and SEGA2 changes. No compilation is required. Choose the desktop ZIP above. GitHub's automatic source archives do not contain the SD kit.

Verify the ZIP against ZIP-SHA256.txt. Back up a dedicated camera-formatted SD card. Extract the ZIP on your computer, copy the contents to the card root preserving RETRO/PLAYER.TGZ and copy SAPP.BIN last. Check the 11 files against SHA256.txt and safely eject the card. Insert it with the camera off, hold **Playback + MENU + OK** and power on. Save your work, switch off, wait for card activity to finish and power on without buttons to return to Nikon.

Use your own games in ROMS/NES (FCEUmm), ROMS/SNES (Snes9x) or ROMS/SEGA (PicoDrive). Hold Select + Start to quit. No games included.

**Experimental.** The original PicoDrive QEMU run measured 59.46 logic ticks/s and 38.5 display submissions/s. Results varied across test hosts and a repeat MOV audio check failed. Cold boot, audio and game performance on a physical Z50 still need verification for this build.

[Поддержать проект / Support the project](https://donatr.ee/zondst/)
