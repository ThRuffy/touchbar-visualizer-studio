# Touch Bar Visualizer Studio (v1.3.3)

Аудио-визуализатор и панель управления для **Apple Touch Bar** на MacBook Pro (T1 / T2) под управлением **Linux** (Arch Linux, Ubuntu, Debian, Fedora, Linux Mint и др.).

## Возможности
- **14 режимов визуализации**: цифровая приборная панель *Nissan 300ZX Z31*, кассетная дека *Nakamichi 80-х*, *Hotline Miami*, *Pioneer / Carrozzeria OEL (25 ретро-сцен)*, *FL Studio*, спектроанализаторы и волны.
- **Сенсорное управление**: свайп по Touch Bar для регулировки громкости и 3 кастомные медиа-кнопки справа (`⏮ ⏯ ⏭`).
- **Графическая студия (`tb`)**: предпросмотр 1:1 в реальном времени, выбор режима энергосбережения (30/60 FPS), авто-перезапуск после сна (T1/T2) и Watchdog.

## Быстрая установка (любой дистрибутив Linux)
```bash
git clone https://github.com/ThRuffy/touchbar-visualizer-studio.git
cd touchbar-visualizer-studio
./install.sh
```

## Установка в Arch Linux (через PKGBUILD)
```bash
makepkg -si
```

## Запуск
После установки служба запускается автоматически. Для открытия окна настроек выполните:
```bash
tb
```
