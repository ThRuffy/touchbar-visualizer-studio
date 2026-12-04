pkgname=touchbar-visualizer-studio
pkgver=1.3.0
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
source=('tb-visualizer.py' 'oel_addon.py' 'oel_ticker.py' 'oel_custom.py' 'tb-gui.py' 'tb-visualizer.service' 'touchbar-visualizer.desktop' 'tb-repair' 'touchbar-visualizer.hook')
sha256sums=('6d1d84bb9918732519de67c2b89ee06c1049832419665f81747b9a683e0fe23c'
            '8418968d716a79ebf528f610313d6a4e7a06e274ad472d5f12421896dc9486bd'
            'ea3262898699669ba20b91bcc59030954b6013fa4beeb098fd3a045936ebd666'
            'e4106665791400cbe5e24f680faf6c38986d9aded26dde9e4f4798ddd8c17005'
            'a55a5c72f05f56be02cd0580de25be66c3e087a05f1cb2e2c195d3058291ad27'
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
