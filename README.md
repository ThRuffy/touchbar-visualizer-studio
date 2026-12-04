# Touch Bar Visualizer Studio (Arch Linux / MacBook Pro)

Аудио-визуализатор реального времени (10 режимов) и сенсорный контроллер для **Apple Touch Bar** на Arch Linux. Работает напрямую через Linux DRM (`appletbdrm`) и `evdev` без зависимости от `tiny-dfr`.

## Совместимые устройства

Визуализатор работает напрямую с драйвером ядра Linux `appletbdrm` и `evdev`.

| Категория | Модели устройств | Примечание |
| :--- | :--- | :--- |
| **✅ Протестировано** | **MacBook Pro 13" 2017 with Touch Bar (`A1706`)** | Стандартное ядро Arch Linux (`Linux 7.3.6-arch1-2`), нативное разрешение `2170×60` px |
| **🟢 Совместимо (должно работать хорошо)** | **MacBook Pro 13" (2016, `A1706`)**<br>**MacBook Pro 15" (2016–2017, `A1707`)** | Идентичный контроллер Touch Bar (`2170×60` px) и стандартный драйвер `appletbdrm` в ядре Arch Linux |
| **🟡 Вероятно совместимо (требует проверки)** | **MacBook Pro 13" / 15" / 16" с чипом T2 (2018–2020: `A1989`, `A2159`, `A1990`, `A2141`, `A2251`, `A2289`)**<br>**MacBook Pro 13" Apple Silicon M1 / M2 (2020–2022, `A2338`)** | Требуется ядро `linux-t2` (`arch-mact2`) или Arch Linux ARM / Asahi (`aarch64`), на части моделей ширина панели `2008×60` px |
| **🔴 Несовместимо** | **MacBook Pro без Touch Bar (2016–2017 `A1708` и старее)**<br>**MacBook Pro 14" / 16" (2021+ на M1/M2/M3/M4 Pro/Max)**<br>**MacBook Air и ноутбуки других производителей** | Отсутствует аппаратный дисплей Apple Touch Bar (`appletbdrm`) |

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

## Автоматическая смена цвета от обоев (Noctalia / Matugen)

Если вы используете **Noctalia Shell** (или `matugen`), визуализатор может автоматически подстраивать свой основной цвет под текущие обои:

1. Скопируйте готовый шаблон из папки `extras/` в директорию шаблонов Noctalia:
   ```bash
   mkdir -p ~/.config/noctalia/templates
   cp extras/noctalia-template.sh ~/.config/noctalia/templates/tb-visualizer.sh
   chmod +x ~/.config/noctalia/templates/tb-visualizer.sh
   ```
2. Подключите его в настройках пользовательских шаблонов Noctalia — при каждой смене обоев цвет Touch Bar будет обновляться мгновенно и без перезапуска службы.

## Скриншоты интерфейса и всех 10 режимов

### Студия настроек (`tb`)
![Студия настроек Touch Bar Visualizer](assets/gui_studio.png)

### Все 10 режимов визуализации (2170×60 px)

1. **FL Studio (Таймер + Осциллограмма + Peak Meter)**
   ![FL Studio](assets/mode_fl_studio.png)
2. **Гладкая волна**
   ![Smooth Wave](assets/mode_smooth_wave.png)
3. **Neon Pulse**
   ![Neon Pulse](assets/mode_neon_pulse.png)
4. **Волна от центра**
   ![Center Wave](assets/mode_center_wave.png)
5. **Fire Equalizer**
   ![Fire Equalizer](assets/mode_fire_eq.png)
6. **Retro Synthwave**
   ![Retro Synthwave](assets/mode_synthwave.png)
7. **Cyber Matrix**
   ![Cyber Matrix](assets/mode_cyber_matrix.png)
8. **Классические столбики**
   ![Classic Bars](assets/mode_classic_bars.png)
9. **Симметричные столбики**
   ![Mirror Bars](assets/mode_mirror_bars.png)
10. **Сегментированные блоки (Hi-Fi)**
    ![Segmented Hi-Fi](assets/mode_segmented.png)

## Тесты производительности

### Тестовый стенд (`fastfetch`)
* **Устройство:** MacBook Pro 13" 2017 with Touch Bar (`A1706`)
* **ОС и ядро:** Arch Linux `x86_64` · Kernel `Linux 7.3.6-arch1-2`
* **Окружение:** `Hyprland 0.57.2` (Wayland)
* **Процессор:** `Intel Core i5-7267U` (4 потока @ 3.50 GHz)
* **Графика:** `Intel Iris Plus Graphics 650` @ 1.05 GHz
* **ОЗУ:** `8 ГБ` (`7.61 GiB`)

### Замеры ресурсов во время воспроизведения музыки (28 FPS, DRM Dumb Buffer + Cava + evdev)

| Компонент | Нагрузка на CPU | Потребление RAM | Примечание |
| :--- | :---: | :---: | :--- |
| **Фоновый движок (`tb-visualizer.service`)** | **~7.8%** | **50.6 МБ** | Векторный рендер на NumPy + прямой вывод в `appletbdrm` |
| **Аудио-анализатор (`cava`)** | **~0.8%** | **~8.5 МБ** | Поток PipeWire (60 частотных полос) |
| **Студия настроек (`tb`, превью включено)** | **~2.5%** | **~36.0 МБ** | Живой предпросмотр `1:1` (1085×60 px) |
| **Студия настроек (`tb`, превью выключено)** | **0.0%** | **~32.0 МБ** | Режим энергосбережения по кнопке в интерфейсе |

## Что нового в v1.3.1
- **25 ретро-анимаций автомагнитол 2000-х (Pioneer Carrozzeria, Kenwood, Sony Xplod, Alpine, JVC)** + витринный авто-демо режим.
- **Пиксельная бегущая строка трека (Pioneer RDS/OEL)** поверх анимаций (`playerctl`, кириллица + латиница, режимы: *Всегда / При смене трека / Выкл.*).
- **Пользовательские анимации в 2 клика (`.gif`, `.mp4`, `.webm`, `.png`, `.jpg`)**: добавление и удаление прямо в окне `tb`, автоматическая обрезка видео по центру под пропорции Touch Bar (**30:1**) и бесконечное зацикливание.
- **Гибкий выбор цвета**: *Оригинал*, *Цвет обоев (Noctalia / Matugen)* или *Свой цвет* через палитру.

### Обновление v1.3.1
- **Новый основной режим «Hotline Miami (пальмы и ночной город)»**: неоновый закат, пролетающие мимо пышные пальмы, ночные здания Майами и отражения в заливе.
- **Оптимизация FPS (без микрофризов)**: кэширование градиентов и фоновый опрос плеера без блокировки главного цикла отрисовки.
