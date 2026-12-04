pkgname=touchbar-visualizer-studio
pkgver=1.2.0
pkgrel=1
pkgdesc="Real-time Apple Touch Bar audio visualizer (10 modes, FL Studio, VFD) and touch gesture controller"
arch=('x86_64')
url="https://github.com"
license=('MIT')
depends=('python' 'tk')
optdepends=(
    'cava: аудио-анализатор спектра в реальном времени'
    'python-numpy: матричный рендеринг графики'
    'python-evdev: свайп громкости и сенсорные кнопки'
    'playerctl: управление плеером и таймер трека'
    'wireplumber: регулировка громкости свайпом'
)
source=('tb-visualizer.py' 'oel_addon.py' 'tb-gui.py' 'tb-visualizer.service' 'touchbar-visualizer.desktop' 'tb-repair' 'touchbar-visualizer.hook')
sha256sums=('6d1d84bb9918732519de67c2b89ee06c1049832419665f81747b9a683e0fe23c'
            '8d0b41e60853d3f4f04c5d1646284c03c1adc085649c5b1d7748fb7a4563f48f'
            '2d767d8ca7b8ab5b9799917f5a7716fbc3adb639e4c14c26e49be3ee19d06a0c'
            '40473d1d6c29e7a1dd05b0b90da8933041bedf01b21eeb4e1800e10a61cb0da4'
            'e2a7d09837a9e45a62b9cc5958aa363245cb570e65b3975af6db1b356fd474f2'
            '147d38f0c1153ea66b798c1c25d10ea4691e5bcb129d3d290e753e5aad7a173e'
            '5b3f02fc8010d431753fd88e06e7230e01f53981033ca0afd4a283cf1fca160e')

package() {
    install -Dm755 "$srcdir/tb-visualizer.py" "$pkgdir/usr/lib/touchbar-visualizer/tb-visualizer.py"
    install -Dm755 "$srcdir/tb-gui.py" "$pkgdir/usr/lib/touchbar-visualizer/tb-gui.py"
    install -Dm755 "$srcdir/tb-repair" "$pkgdir/usr/bin/tb-repair"
    install -Dm644 "$srcdir/tb-visualizer.service" "$pkgdir/usr/lib/systemd/system/tb-visualizer.service"
    install -Dm644 "$srcdir/touchbar-visualizer.desktop" "$pkgdir/usr/share/applications/touchbar-visualizer.desktop"
    install -Dm644 "$srcdir/touchbar-visualizer.hook" "$pkgdir/usr/share/libalpm/hooks/touchbar-visualizer.hook"

    install -dm755 "$pkgdir/usr/bin"
    cat << 'BIN' > "$pkgdir/usr/bin/tb"
#!/bin/sh
exec /usr/bin/python3 /usr/lib/touchbar-visualizer/tb-gui.py "$@"
BIN
    chmod 755 "$pkgdir/usr/bin/tb"
}
