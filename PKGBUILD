pkgname=touchbar-visualizer-studio
pkgver=1.3.4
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
source=('tb-visualizer.py' 'oel_addon.py' 'oel_ticker.py' 'oel_custom.py' 'tb-visualizer-resume' 'tb-gui.py' 'tb-visualizer.service' 'touchbar-visualizer.desktop' 'tb-repair' 'touchbar-visualizer.hook')
sha256sums=('5f44835246b017fa5a5194c268423910a07f51cc55a747c3fe1ac82e56d658be'
            '22eba2d1393bbebd2a3323b074ebc8a32ea41d08b6a67c85804d25e36ef6f25c'
            'ea3262898699669ba20b91bcc59030954b6013fa4beeb098fd3a045936ebd666'
            'e4106665791400cbe5e24f680faf6c38986d9aded26dde9e4f4798ddd8c17005'
            'b6ed7245a088c3dec41bf6b0cc8154df8bb824cad04b0e3fbf6bc3198876e29d'
            '9d71c39e159c48c4b0da4a406f9db0e6a893e4035769b79448235bd51621ea06'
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
