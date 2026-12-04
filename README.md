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

## Скриншоты интерфейса и всех режимов

### Студия настроек (`tb`)
![Студия настроек Touch Bar Visualizer](assets/gui_studio.png)

### Все 10 режимов визуализации + эффект VFD (2170×60 px)

1. **FL Studio (Таймер + Осциллограмма + Peak Meter)**
   ![FL Studio](assets/mode_fl_studio.png)
2. **Эффект старого дисплея (VFD / LCD)**
   ![VFD Mode](assets/mode_vfd.png)
3. **Гладкая волна**
   ![Smooth Wave](assets/mode_smooth_wave.png)
4. **Neon Pulse**
   ![Neon Pulse](assets/mode_neon_pulse.png)
5. **Волна от центра**
   ![Center Wave](assets/mode_center_wave.png)
6. **Fire Equalizer**
   ![Fire Equalizer](assets/mode_fire_eq.png)
7. **Retro Synthwave**
   ![Retro Synthwave](assets/mode_synthwave.png)
8. **Cyber Matrix**
   ![Cyber Matrix](assets/mode_cyber_matrix.png)
9. **Классические столбики**
   ![Classic Bars](assets/mode_classic_bars.png)
10. **Симметричные столбики**
    ![Mirror Bars](assets/mode_mirror_bars.png)
11. **Сегментированные блоки (Hi-Fi)**
    ![Segmented Hi-Fi](assets/mode_segmented.png)

## Тесты производительности (MacBook Pro, Arch Linux)

Реальные замеры во время воспроизведения музыки (28 FPS, прямой DRM Dumb Buffer + Cava + evdev):

| Компонент | Нагрузка на CPU | Потребление RAM | Примечание |
| :--- | :---: | :---: | :--- |
| **Фоновый движок (`tb-visualizer.service`)** | **~7.8%** | **50.6 МБ** | Векторный рендер на NumPy + прямой вывод в `appletbdrm` |
| **Аудио-анализатор (`cava`)** | **~0.8%** | **~8.5 МБ** | Поток PipeWire (60 частотных полос) |
| **Студия настроек (`tb`, превью включено)** | **~2.5%** | **~36.0 МБ** | Живой предпросмотр `1:1` (1085×60 px) |
| **Студия настроек (`tb`, превью выключено)** | **0.0%** | **~32.0 МБ** | Режим энергосбережения по кнопке в интерфейсе |
