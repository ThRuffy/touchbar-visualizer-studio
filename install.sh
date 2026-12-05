#!/usr/bin/env bash
set -e

echo "==> Установка Touch Bar Visualizer Studio..."

if [ -f /etc/os-release ]; then
    . /etc/os-release
    OS_ID="${ID,,}"
    OS_LIKE="${ID_LIKE,,}"
else
    OS_ID="unknown"
    OS_LIKE=""
fi

echo "==> Установка зависимостей для: $OS_ID"
if [[ "$OS_ID" == "arch" || "$OS_LIKE" == *"arch"* ]]; then
    sudo pacman -S --needed --noconfirm python tk python-numpy python-evdev python-pillow cava playerctl wireplumber
elif [[ "$OS_ID" == "ubuntu" || "$OS_ID" == "debian" || "$OS_ID" == "linuxmint" || "$OS_LIKE" == *"debian"* || "$OS_LIKE" == *"ubuntu"* ]]; then
    sudo apt-get update
    sudo apt-get install -y python3 python3-tk python3-numpy python3-evdev python3-pil cava playerctl wireplumber
elif [[ "$OS_ID" == "fedora" || "$OS_LIKE" == *"fedora"* ]]; then
    sudo dnf install -y python3 python3-tkinter python3-numpy python3-evdev python3-pillow cava playerctl wireplumber
else
    echo "Неизвестный дистрибутив ($OS_ID). Установите вручную: python3, tkinter, numpy, evdev, pillow, cava, playerctl, wireplumber"
fi

echo "==> Копирование файлов приложения..."
sudo mkdir -p /usr/lib/touchbar-visualizer
sudo cp -f tb-visualizer.py tb-gui.py oel_addon.py /usr/lib/touchbar-visualizer/
sudo chmod +x /usr/lib/touchbar-visualizer/tb-visualizer.py /usr/lib/touchbar-visualizer/tb-gui.py

sudo ln -sf /usr/lib/touchbar-visualizer/tb-gui.py /usr/bin/tb
sudo ln -sf /usr/lib/touchbar-visualizer/tb-gui.py /usr/bin/touchbar-visualizer-gui

if [ -f tb-visualizer.desktop ]; then
    sudo install -Dm644 tb-visualizer.desktop /usr/share/applications/tb-visualizer.desktop
fi

if [ -f tb-visualizer.service ]; then
    sudo install -Dm644 tb-visualizer.service /etc/systemd/system/tb-visualizer.service
else
    sudo tee /etc/systemd/system/tb-visualizer.service > /dev/null << 'SRV'
[Unit]
Description=MacBook Touch Bar Audio Visualizer
After=sound.target graphical-session.target

[Service]
Type=simple
ExecStart=/usr/bin/python3 /usr/lib/touchbar-visualizer/tb-visualizer.py
Restart=always
RestartSec=2

[Install]
WantedBy=multi-user.target
SRV
fi

sudo systemctl daemon-reload
sudo systemctl enable --now tb-visualizer.service

echo "==> Готово! Запустите настройку командой: tb"
