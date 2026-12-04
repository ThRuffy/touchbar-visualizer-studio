# Touch Bar Visualizer Studio (v1.3.0)

Аудио-визуализатор, сенсорный контроллер и ретро-дисплей автомагнитол 2000-х для **Apple MacBook Pro (T2 / Intel)** на **Arch Linux / Wayland**.

## Что нового в v1.3.0
- **25 OEL-анимаций автомагнитол 2000-х** (Pioneer Carrozzeria, Kenwood, Sony Xplod, Alpine, JVC) + авто-демо режим.
- **Бегущая строка трека (Pioneer RDS/OEL)** поверх анимаций (`playerctl`, кириллица + латиница).
- **Пользовательские анимации в 2 клика** (`.gif`, `.mp4`, `.webm`, `.png`, `.jpg`): загрузка и удаление прямо из окна `tb`, авто-обрезка видео под пропорции Touch Bar (**30:1**) без искажений.
- **Гибкие цвета**: Оригинал, Цвет обоев (Noctalia / Matugen) или Свой цвет + эффект старого VFD/LCD экрана.

## Установка (Arch Linux)
```bash
git clone https://github.com && cd touchbar-visualizer-studio && makepkg -si
```
