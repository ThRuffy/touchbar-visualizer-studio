# Touch Bar Visualizer Studio (Arch Linux / MacBook Pro)

Аудио-визуализатор реального времени (10 режимов) и сенсорный контроллер для **Apple Touch Bar** на Arch Linux. Работает напрямую через Linux DRM (`appletbdrm`) и `evdev` без зависимости от `tiny-dfr`.

## Возможности
- **10 режимов визуализации:** FL Studio (таймер трека/часов + осциллограмма + Peak Meter), Гладкая волна, Neon Pulse, Волна от центра, Fire Equalizer, Retro Synthwave, Cyber Matrix, Классические столбики, Симметричные столбики, Сегментированные блоки (Hi-Fi).
- **Эффект старого дисплея (VFD / LCD):** имитация неактивных элементов, шкал и сетки усилителя в любом режиме.
- **Сенсорное управление:** плавный относительный свайп громкости по всей ширине тачбара и 3 сенсорные кнопки управления плеером (`⏮`, `⏯`, `⏭`) справа.
- **Студия настроек (`tb`):** живой предпросмотр `1:1` с кнопкой отключения для экономии CPU, масштабирование интерфейса `A-` / `A+` и экран автодиагностики при нехватке пакетов.

## Быстрая установка

### Способ 1: Сборка из исходников (одной командой)
```bash
git clone https://github.com && cd touchbar-visualizer-studio && makepkg -si
sudo systemctl enable --now tb-visualizer.service
```

### Способ 2: Из готового файла `.pkg.tar.zst` (Releases)
```bash
sudo pacman -U touchbar-visualizer-studio-*.pkg.tar.zst
sudo systemctl enable --now tb-visualizer.service
```

## Запуск и восстановление
- Открыть настройки: команда `tb` в терминале или ярлык **Touch Bar Visualizer Studio** в меню приложений.
- Починить в один клик после любого обновления системы: команда **`tb-repair`** в терминале.
