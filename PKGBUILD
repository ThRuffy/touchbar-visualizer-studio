pkgname=touchbar-visualizer-studio
pkgver=1.3.6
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
sha256sums=('d83753813376a620b7cfa40994229c7990f4bb77e633279b55c6b31a203d2461'
            'f2f51d02a29dc30b63d4c02506996fb6e077d9c1b1031a93117f945e8df21435'
            'ea3262898699669ba20b91bcc59030954b6013fa4beeb098fd3a045936ebd666'
            'e4106665791400cbe5e24f680faf6c38986d9aded26dde9e4f4798ddd8c17005'
            'b6ed7245a088c3dec41bf6b0cc8154df8bb824cad04b0e3fbf6bc3198876e29d'
            'ac91c7ebb447deafb2d4b0fc5cc3f1ed5b686616dc4602d044187be2f40abb96'
            '40473d1d6c29e7a1dd05b0b90da8933041bedf01b21eeb4e1800e10a61cb0da4'
            'e2a7d09837a9e45a62b9cc5958aa363245cb570e65b3975af6db1b356fd474f2'
            '147d38f0c1153ea66b798c1c25d10ea4691e5bcb129d3d290e753e5aad7a173e'
            '5b3f02fc8010d431753fd88e06e7230e01f53981033ca0afd4a283cf1fca160e')

package() {
    install -Dm644 "$srcdir/oel_addon.py" "$pkgdir/usr/lib/touchbar-visualizer/oel_addon.py"
    install -Dm644 "$srcdir/oel_ticker.py" "$pkgdir/usr/lib/touchbar-visualizer/oel_ticker.py"
    install -Dm644 "$srcdir/oel_custom.py" "$pkgdir/usr/lib/touchbar-visualizer/oel_custom.py"
    install -Dm755 "$srcdir/tb-visualizer-resume" "$pkgdir/usr/lib/touchbar-visualizer/tb-visualizer-resume"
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

    install -d "$pkgdir/etc/systemd/system"
    cat << 'RESEOF' > "$pkgdir/etc/systemd/system/tb-visualizer-resume.service"
[Unit]
Description=Restart Touch Bar Visualizer after sleep/resume
After=suspend.target hibernate.target hybrid-sleep.target suspend-then-hibernate.target

[Service]
Type=oneshot
ExecStartPre=/bin/sleep 6
ExecStart=/usr/bin/systemctl restart tb-visualizer.service

[Install]
WantedBy=suspend.target hibernate.target hybrid-sleep.target suspend-then-hibernate.target
RESEOF
}
