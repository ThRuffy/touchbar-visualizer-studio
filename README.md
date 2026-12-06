# Touch Bar Visualizer Studio

Аудио-визуализатор реального времени (**14 режимов**) и сенсорный контроллер для **Apple Touch Bar** на MacBook Pro (Linux: Arch Linux, Ubuntu, Debian, Fedora, Linux Mint и др.). Работает напрямую через Linux DRM (`appletbdrm`) и `evdev` без зависимости от `tiny-dfr`.

## Совместимые устройства

Визуализатор работает напрямую с драйвером ядра Linux `appletbdrm` и `evdev`.

| Категория | Модели устройств | Примечание |
| :--- | :--- | :--- |
| **✅ Протестировано** | **MacBook Pro 13" 2017 with Touch Bar (`A1706`)** | Стандартное ядро Arch Linux (`Linux 7.3.6-arch1-2`), нативное разрешение `2170×60` px |
| **🟢 Совместимо (должно работать хорошо)** | **MacBook Pro 13" (2016, `A1706`)**<br>**MacBook Pro 15" (2016–2017, `A1707`)** | Идентичный контроллер Touch Bar (`2170×60` px) и стандартный драйвер `appletbdrm` в ядре Linux |
| **🟡 Вероятно совместимо (требует проверки)** | **MacBook Pro 13" / 15" / 16" с чипом T2 (2018–2020: `A1989`, `A2159`, `A1990`, `A2141`, `A2251`, `A2289`)**<br>**MacBook Pro 13" Apple Silicon M1 / M2 (2020–2022, `A2338`)** | Требуется ядро `linux-t2` (`arch-mact2`) или Linux ARM / Asahi (`aarch64`), на части моделей ширина панели `2008×60` px |
| **🔴 Несовместимо** | **MacBook Pro без Touch Bar (2016–2017 `A1708` и старее)**<br>**MacBook Pro 14" / 16" (2021+ на M1/M2/M3/M4 Pro/Max)**<br>**MacBook Air и ноутбуки других производителей** | Отсутствует аппаратный дисплей Apple Touch Bar (`appletbdrm`) |

## Возможности

- **Winamp Classic 2.9**: легендарный плеер с зелёным таймером, 19-полосным спектроанализатором, бегущей строкой трека, индикаторами `128KBPS / 48KHZ / STEREO`, мини-плейлистом и объёмными металлическими кнопками.
- **Системный монитор MacBook (`CPU / RAM / Temp / Батарея`)**: инженерная панель телеметрии в реальном времени с графиками загрузки ядер, частотой GHz, сетевыми индикаторами `RX/TX`, температурой и ваттметром батареи.
- **Эффект ЭЛТ-монитора (CRT)**: настраиваемый пост-фильтр кинескопа со строчной развёрткой (сканлайнами), апертурной решёткой Trinitron, RGB-сдвигом и бегущим лучом.
- **Аппаратно-пиксельный регулятор яркости Touch Bar (`5%–100%`)**: плавное управление яркостью всей OLED-матрицы без влияния на основной дисплей ноутбука.
- **Защита от выгорания OLED и автопереключение**: циклический сдвиг пикселей (`Pixel Shift` на 1–2 px каждые 2 минуты), авто-переход в системный монитор в тишине и авто-эконом `30 FPS` от аккумулятора.
- **Ретро-интерфейс Windows XP Luna и 3D-робот обновлений**: переключение окна настроек в классический стиль Windows XP и встроенный 3D-ассистент автообновления при выходе новых релизов на GitHub.
- **14 режимов визуализации:**
  - *Ретро-техника и авто 80-х:* **Pioneer / Carrozzeria OEL (25 ретро-сцен + загрузка своих GIF/видео/фото)**, **Nissan 300ZX Z31** (цифровая VFD-приборка с 7-сегментным спидометром, тахометром, 3D-моделью авто и часами), **Кассетная дека Nakamichi 80-х** (вращающиеся бобины с лентой, счётчик, 2-строчный янтарный дисплей трека и таймера), **Hotline Miami** (ночной город, скорость от звука и спорткар на дороге).
  - *Эквалайзеры и волны:* FL Studio (таймер трека/часов + осциллограмма + Peak Meter), Гладкая волна, Neon Pulse, Волна от центра, Fire Equalizer, Классические столбики, Симметричные столбики, Сегментированные блоки (Hi-Fi).
  - *Киберпанк и матрица:* Retro Synthwave, Cyber Matrix.
- **Эффект старого дисплея (VFD / LCD):** имитация неактивных элементов, шкал и сетки усилителя в любом режиме (4 цветовых профиля).
- **Сенсорное управление и кастомные кнопки:** плавный относительный свайп громкости по всей ширине тачбара и 3 сенсорные кнопки управления плеером (`⏮`, `⏯`, `⏭`) справа, автоматически меняющие дизайн под выбранный ретро-режим.
- **Студия настроек (`tb`):** живой предпросмотр `1:1` с кнопкой отключения для экономии CPU, масштабирование интерфейса `A-` / `A+`, режим энергосбережения `30 / 60 FPS`, авто-перезапуск после сна (T1/T2) и Watchdog.

## Быстрая установка

### Способ 1: Любой дистрибутив Linux (Ubuntu, Debian, Fedora, Mint, Arch)
Универсальный скрипт `./install.sh` сам определит дистрибутив, установит зависимости и запустит системную службу:
```bash
git clone https://github.com/ThRuffy/touchbar-visualizer-studio.git
cd touchbar-visualizer-studio
./install.sh
```

### Способ 2: Arch Linux (сборка пакета через `PKGBUILD`)
```bash
git clone https://github.com/ThRuffy/touchbar-visualizer-studio.git && cd touchbar-visualizer-studio && makepkg -si
sudo systemctl enable --now tb-visualizer.service
```

### Способ 3: Arch Linux из готового файла `.pkg.tar.zst` (Releases)
```bash
sudo pacman -U touchbar-visualizer-studio-*.pkg.tar.zst
sudo systemctl enable --now tb-visualizer.service
```

## Запуск и восстановление
- Открыть настройки: команда `tb` в терминале или ярлык **Touch Bar Visualizer Studio** в меню приложений.
- Починить в один клик после любого обновления ядра или системы: команда **`tb-repair`** в терминале или кнопка **«Сброс / Разморозить»** в настройках.

## Автоматическая смена цвета от обоев (Noctalia / Matugen)

Если вы используете **Noctalia Shell** (или `matugen`), визуализатор может автоматически подстраивать свой основной цвет под текущие обои:

1. Скопируйте готовый шаблон из папки `extras/` в директорию шаблонов Noctalia:
   ```bash
   mkdir -p ~/.config/noctalia/templates
   cp extras/noctalia-template.sh ~/.config/noctalia/templates/tb-visualizer.sh
   chmod +x ~/.config/noctalia/templates/tb-visualizer.sh
   ```
2. Подключите его в настройках пользовательских шаблонов Noctalia — при каждой смене обоев цвет Touch Bar будет обновляться мгновенно и без перезапуска службы.

## Скриншоты интерфейса и режимов

### Студия настроек (`tb`)
![Студия настроек Touch Bar Visualizer](assets/gui_studio.png)

### Режимы визуализации (2170×60 px)

1. **Pioneer / Carrozzeria OEL (25 ретро-сцен)**
   ![Pioneer OEL](assets/mode_oel.png)
2. **Nissan 300ZX Z31 (Цифровая приборка 80-х)**
   ![Nissan 300ZX Z31](assets/mode_300zx.png)
3. **Кассетная дека Nakamichi 80-х**
   ![Кассетная дека Nakamichi](assets/mode_cassette.png)
4. **Hotline Miami (Ночной город и спорткар)**
   ![Hotline Miami](assets/mode_hotline.png)
5. **FL Studio (Таймер + Осциллограмма + Peak Meter)**
   ![FL Studio](assets/mode_fl_studio.png)
6. **Гладкая волна**
   ![Smooth Wave](assets/mode_smooth_wave.png)
7. **Neon Pulse**
   ![Neon Pulse](assets/mode_neon_pulse.png)
8. **Волна от центра**
   ![Center Wave](assets/mode_center_wave.png)
9. **Fire Equalizer**
   ![Fire Equalizer](assets/mode_fire_eq.png)
10. **Retro Synthwave**
   ![Retro Synthwave](assets/mode_synthwave.png)
11. **Cyber Matrix**
   ![Cyber Matrix](assets/mode_cyber_matrix.png)
12. **Классические столбики**
   ![Classic Bars](assets/mode_classic_bars.png)
13. **Симметричные столбики**
   ![Mirror Bars](assets/mode_mirror_bars.png)
14. **Сегментированные блоки (Hi-Fi)**
    ![Segmented Hi-Fi](assets/mode_segmented.png)

## Тесты производительности

### Тестовый стенд (`fastfetch`)
* **Устройство:** MacBook Pro 13" 2017 with Touch Bar (`A1706`)
* **ОС и ядро:** Arch Linux `x86_64` · Kernel `Linux 7.3.6-arch1-2`
* **Окружение:** `Hyprland 0.57.2` (Wayland)
* **Процессор:** `Intel Core i5-7267U` (4 потока @ 3.50 GHz)
* **Графика:** `Intel Iris Plus Graphics 650` @ 1.05 GHz
* **ОЗУ:** `8 ГБ` (`7.61 GiB`)

### Замеры ресурсов во время воспроизведения музыки (DRM Dumb Buffer + Cava + evdev)

| Компонент | Нагрузка на CPU | Потребление RAM | Примечание |
| :--- | :---: | :---: | :--- |
| **Фоновый движок (`tb-visualizer.service`)** | **~7.8%** | **50.6 МБ** | Векторный рендер на NumPy + прямой вывод в `appletbdrm` |
| **Аудио-анализатор (`cava`)** | **~0.8%** | **~8.5 МБ** | Поток PipeWire (60 частотных полос) |
| **Студия настроек (`tb`, превью включено)** | **~2.5%** | **~36.0 МБ** | Живой предпросмотр `1:1` (1085×60 px) |
| **Студия настроек (`tb`, превью выключено)** | **0.0%** | **~32.0 МБ** | Режим энергосбережения по кнопке в интерфейсе |

- **Классический Touch Bar (Control Strip + F1–F12 + Esc)**: режим стандартных системных клавиш управления яркости, подсветки клавиатуры, медиа и громкости.
