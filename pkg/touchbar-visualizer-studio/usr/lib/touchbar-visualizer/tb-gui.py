import sys as _sys_cli, os as _os_cli
VIRTUAL_MODE = ('--virtual' in _sys_cli.argv[1:]) or (_os_cli.environ.get('TB_VIRTUAL') == '1')
DEBUG_MODE = ('-d' in _sys_cli.argv[1:]) or ('--debug' in _sys_cli.argv[1:])
import math
import threading
#!/usr/bin/env python3
import sys
sys.path.insert(0, '/usr/lib/touchbar-visualizer')
from oel_custom import list_custom_scenes, import_custom_file, delete_custom_scene
import os, json, subprocess
import tkinter as tk
from tkinter import colorchooser, font as tkfont, font as tkfont
import numpy as np

CFG_PATH = os.path.expanduser("~/.config/tb-visualizer.json")
ERR_PATH = "/dev/shm/tb_error.log"

MODES = [
    ("oel_studio", "Pioneer / Carrozzeria OEL (25 ретро-сцен)"),
    ("oel_300zx", "Nissan 300ZX Z31 (цифровая приборка 80-х)"),
    ("oel_cassette", "Кассетная дека Nakamichi 80-х (бобины + VFD)"),
    ("oel_winamp", "Winamp Classic (2.9 / Спектроанализатор + EQ)"),
    ("oel_hotline", "Hotline Miami (пальмы, город и спорткар)"),
    ("fl_studio", "FL Studio (Таймер + Осциллограмма + Peak Meter)"),
    ("cyber_matrix", "Cyber Matrix (цифровой дождь от басов)"),
    
    ("bars", "Классические столбики"),
    ("mirror_bars", "Симметричные столбики (от центра)"),
    ("segments", "Сегментированные блоки (Hi-Fi)"),
    ("synthwave", "Retro Synthwave (ретро-сетка 80-х)"),
    ("fire_bars", "Fire Equalizer (огненный тепловой спектр)"),
    ("smooth_wave", "Гладкая волна (непрерывная линия)"),
    ("neon_pulse", "Neon Pulse (волна с зеркальным отражением)"),
    ("center_wave", "Волна от центра (звуковая дорожка)"),
    
    
    ("oel_sysmon", "Системный монитор MacBook (CPU / RAM / TEMP / BAT)"),
    ("touchbar_classic", "Классический Touch Bar (Control Strip + F1–F12 + Esc)"),
]

DEFAULT_CFG = {
    "mode": "fl_studio", "use_noctalia": True, "color": "#00e5ff", "line_color": "#ffffff",
    "custom_fill": False, "fill_color": "#006688", "bottom_dim": 1.0, "saturation": 0.55,
    "gain": 1.2, "bar_gap": 5, "show_buttons": True, "show_peaks": False,
    "line_thickness": 2, "wave_smooth": 2, "peak_fall": 1.2, "segments_count": 12,
    "fl_timer_mode": "track", "fl_sharpness": 1.0, "fl_timer_w": 262, "fl_meter_w": 365, "matrix_speed": 1.0, "reflect_size": 0.4, "reflect_dim": 0.35, "old_display_on": True, "old_display": 0.45, "old_display_tint": "vfd_green", "oel_theme": "pioneer_cyan", "oel_speed": 1.0, "oel_bass": 1.0, "oel_pixel": 3, "oel_grid": 0.14, "oel_ticker_mode": "always", "oel_ticker_speed": 22.0, "ui_scale": 1.3, "ui_scale": 1.3,
}

def load_cfg():
    cfg = dict(DEFAULT_CFG)
    try:
        if os.path.exists(CFG_PATH):
            cfg.update(json.load(open(CFG_PATH, "r", encoding="utf-8")))
    except Exception:
        pass
    return cfg

def save_cfg(cfg):
    os.makedirs(os.path.dirname(CFG_PATH), exist_ok=True)
    with open(CFG_PATH + ".tmp", "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)
    os.replace(CFG_PATH + ".tmp", CFG_PATH)

import sys, shutil, importlib.util

def check_dependencies_screen():
    missing_pkgs = []
    missing_desc = []
    for b_name, pkg_name, desc in [
        ("cava", "cava", "Аудио-анализатор спектра (cava)"),
        ("playerctl", "playerctl", "Управление плеером и таймером трека (playerctl)"),
        ("wpctl", "wireplumber", "Регулировка громкости свайпом (wireplumber / wpctl)"),
    ]:
        if not shutil.which(b_name):
            if pkg_name not in missing_pkgs: missing_pkgs.append(pkg_name)
            missing_desc.append(f"• {desc}")

    for m_name, pkg_name, desc in [
        ("numpy", "python-numpy", "Библиотека матричной графики (python-numpy)"),
        ("evdev", "python-evdev", "Драйвер сенсорных нажатий и свайпа (python-evdev)"),
    ]:
        if importlib.util.find_spec(m_name) is None:
            if pkg_name not in missing_pkgs: missing_pkgs.append(pkg_name)
            missing_desc.append(f"• {desc}")

    has_tb_drm = False
    if os.path.exists("/sys/class/drm"):
        for name in os.listdir("/sys/class/drm"):
            uev = f"/sys/class/drm/{name}/device/uevent"
            if os.path.exists(uev) and "appletbdrm" in open(uev).read():
                has_tb_drm = True
                break
    if not has_tb_drm and not VIRTUAL_MODE:
        missing_desc.append("• Модуль ядра appletbdrm (экран Apple Touch Bar не обнаружен)")

    if not missing_desc:
        return True

    err_root.mainloop()
    return False

if not check_dependencies_screen():
    raise SystemExit(1)

cfg = load_cfg()
root = tk.Tk()
root.title("Touch Bar Visualizer Studio")
root.configure(bg="#181a1f")
root.geometry("1130x820")

xp_titlebar = tk.Frame(root, bg="#0055E5", height=26)
xp_top_glare = tk.Frame(xp_titlebar, bg="#3B87FF", height=3)
xp_top_glare.pack(fill="x", side="top")
xp_bot_shadow = tk.Frame(xp_titlebar, bg="#003399", height=2)
xp_bot_shadow.pack(fill="x", side="bottom")
tk.Label(xp_titlebar, text="  🪟 Touch Bar Visualizer Studio — Windows XP Edition", bg="#0055E5", fg="white", font=("Tahoma", 9, "bold")).pack(side="left", pady=2)
tk.Button(xp_titlebar, text="✕", bg="#E0433E", fg="white", activebackground="#FF5A54", activeforeground="white", font=("Tahoma", 8, "bold"), relief="raised", bd=1, padx=6, pady=0, command=root.destroy).pack(side="right", padx=4, pady=2)

preview_frame = tk.LabelFrame(root, text=" ЖИВОЙ ПРЕДПРОСМОТР TOUCH BAR (1:1) ", bg="#181a1f", fg="#abb2bf", padx=8, pady=5)
preview_frame.pack(fill="x", padx=12, pady=(8, 4))

preview_enabled = tk.BooleanVar(value=True)
prev_hdr = tk.Frame(preview_frame, bg="#181a1f")
prev_hdr.pack(fill="x", pady=(0, 3))

lbl_srv_status = tk.Label(prev_hdr, text="● Служба активна", bg="#181a1f", fg="#55ff88")
lbl_srv_status.pack(side="left")

def toggle_preview():
    on = not preview_enabled.get()
    preview_enabled.set(on)
    if on:
        btn_prev_toggle.configure(text="👁 Скрыть превью", bg="#282c34")
        preview_label.pack(pady=(2, 0))
    else:
        btn_prev_toggle.configure(text="👁 Показать превью", bg="#3e4451")
        preview_label.pack_forget()

btn_prev_toggle = tk.Button(prev_hdr, text="👁 Скрыть превью", bg="#282c34", fg="#dcdfe4", relief="flat", padx=8, pady=2, command=toggle_preview)
btn_prev_toggle.pack(side="right")

LOCAL_VER = "1.3.6-b-a"

def _spawn_3d_update_robot(remote_ver):
    if getattr(root, "_robot_shown", False):
        return
    root._robot_shown = True

    # Встраиваем компактную панель с 3D-роботом прямо в правую/нижнюю часть окна только когда есть обновление
    r_frame = tk.Frame(root, bg="#14171f", highlightbackground="#38e8ff", highlightthickness=1, padx=10, pady=6)
    r_frame.pack(fill="x", padx=12, pady=(0, 8), before=main_cols)

    cv = tk.Canvas(r_frame, width=78, height=74, bg="#14171f", highlightthickness=0)
    cv.pack(side="left", padx=(0, 10))

    info_f = tk.Frame(r_frame, bg="#14171f")
    info_f.pack(side="left", fill="both", expand=True)

    tk.Label(info_f, text=f"Привет! Вышла новая версия v{remote_ver} (у вас v{LOCAL_VER})", bg="#14171f", fg="#55ff88", anchor="w").pack(fill="x")
    lbl_msg = tk.Label(info_f, text="Пожалуйста, обнови меня — я сам скачаю файлы и перезапущу Touch Bar!", bg="#14171f", fg="#dcdfe4", anchor="w")
    lbl_msg.pack(fill="x", pady=(1, 4))

    btn_f = tk.Frame(info_f, bg="#14171f")
    btn_f.pack(fill="x")

    def _do_auto_update():
        btn_upd.configure(state="disabled", text="⏳ Обновляюсь...")
        lbl_msg.configure(text="Загружаю обновление с GitHub и перезапускаю службу...", fg="#ffcc55")
        def _worker():
            cmd = (
                "REPO_DIR=''; "
                "for d in /home/qwlff/tb-github \"$HOME/tb-github\" \"$HOME/touchbar-visualizer-studio\"; do "
                "  [ -d \"$d/.git\" ] && REPO_DIR=\"$d\" && break; "
                "done; "
                "if [ -n \"$REPO_DIR\" ]; then "
                "  cd \"$REPO_DIR\" && git pull --ff-only && cp -f tb-visualizer.py tb-gui.py oel_addon.py /usr/lib/touchbar-visualizer/ && systemctl restart tb-visualizer.service; "
                "else "
                "  TMP_D=$(mktemp -d) && git clone --depth 1 https://github.com/ThRuffy/touchbar-visualizer-studio.git \"$TMP_D\" && "
                "  cp -f \"$TMP_D\"/*.py /usr/lib/touchbar-visualizer/ && rm -rf \"$TMP_D\" && systemctl restart tb-visualizer.service; "
                "fi"
            )
            res = subprocess.run(["pkexec", "sh", "-c", cmd], capture_output=True, text=True)
            if res.returncode == 0:
                def _on_ok():
                    lbl_msg.configure(text="✅ Готово! Перезапускаю окно студии...", fg="#55ff88")
                    root.after(1200, lambda: os.execv(sys.executable, [sys.executable] + sys.argv))
                root.after(0, _on_ok)
            else:
                def _on_err():
                    btn_upd.configure(state="normal", text="🔄 Повторить обновление")
                    lbl_msg.configure(text="⚠️ Не удалось обновить автоматически. Проверьте интернет или права.", fg="#ff6666")
                root.after(0, _on_err)
        threading.Thread(target=_worker, daemon=True).start()

    btn_upd = tk.Button(btn_f, text="🚀 Обновить сейчас", bg="#2ecc71", fg="#0d1117", activebackground="#27ae60", relief="flat", padx=12, pady=3, command=_do_auto_update)
    btn_upd.pack(side="left")

    tk.Button(btn_f, text="Позже", bg="#282c34", fg="#abb2bf", relief="flat", padx=8, pady=3, command=r_frame.destroy).pack(side="left", padx=(6, 0))

    # 3D-рендер вращающегося робота на Canvas (голова-куб, антенна со сферой, туловище, руки, мигающие глаза)
    ang = [0.0]
    def _anim_3d_robot():
        if not cv.winfo_exists():
            return
        cv.delete("all")
        ang[0] += 0.08
        ca, sa = math.cos(ang[0]), math.sin(ang[0])
        cx, cy = 39, 40

        def proj(x, y, z):
            rx = x * ca - z * sa
            rz = x * sa + z * ca
            f = 75.0 / (75.0 + rz)
            return cx + rx * f, cy + y * f, rz

        def draw_box(x0, y0, z0, x1, y1, z1, col_edge, col_fill=""):
            pts = [
                proj(x0, y0, z0), proj(x1, y0, z0), proj(x1, y1, z0), proj(x0, y1, z0),
                proj(x0, y0, z1), proj(x1, y0, z1), proj(x1, y1, z1), proj(x0, y1, z1)
            ]
            faces = [
                (0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4),
                (2, 3, 7, 6), (1, 2, 6, 5), (0, 3, 7, 4)
            ]
            faces.sort(key=lambda fc: sum(pts[i][2] for i in fc) / 4.0, reverse=True)
            for fc in faces:
                poly = [coord for i in fc for coord in (pts[i][0], pts[i][1])]
                cv.create_polygon(poly, fill=col_fill if col_fill else "#1b2230", outline=col_edge, width=1.4)

        # Туловище и руки
        draw_box(-12, 2, -8, 12, 22, 8, "#38e8ff", "#1a2636")
        swing = math.sin(ang[0] * 2.0) * 4.0
        draw_box(-18, 4 + swing, -4, -13, 18 + swing, 4, "#61afef", "#1a2636")
        draw_box(13, 4 - swing, -4, 18, 18 - swing, 4, "#61afef", "#1a2636")
        # Голова 3D-робота
        draw_box(-15, -20, -11, 15, 0, 11, "#55ff88", "#1c2b28")
        # Антенна на макушке
        ax0, ay0, _ = proj(0, -20, 0)
        ax1, ay1, _ = proj(0, -30, 0)
        cv.create_line(ax0, ay0, ax1, ay1, fill="#ffcc55", width=2)
        cv.create_oval(ax1 - 3, ay1 - 3, ax1 + 3, ay1 + 3, fill="#ff5555", outline="#ffcc55")
        # Светящиеся глаза на передней грани головы (когда голова повёрнута к зрителю)
        if ca > -0.2:
            ex1, ey1, _ = proj(-6, -11, -11.5)
            ex2, ey2, _ = proj(6, -11, -11.5)
            blink = (int(ang[0] * 4) % 18) != 0
            ec = "#38e8ff" if blink else "#1c2b28"
            cv.create_oval(ex1 - 2.5, ey1 - 2.5, ex1 + 2.5, ey1 + 2.5, fill=ec, outline="")
            cv.create_oval(ex2 - 2.5, ey2 - 2.5, ex2 + 2.5, ey2 + 2.5, fill=ec, outline="")

        root.after(45, _anim_3d_robot)

    _anim_3d_robot()

def _check_github_updates():
    try:
        import urllib.request
        req = urllib.request.Request(
            "https://github.com",
            headers={"User-Agent": "tb-visualizer-updater"}
        )
        with urllib.request.urlopen(req, timeout=4) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            tag = str(data.get("tag_name", "")).lstrip("v").strip()
            def _ver_tuple(v):
                return tuple(int(x) for x in v.split(".") if x.isdigit())
            if tag and _ver_tuple(tag) > _ver_tuple(LOCAL_VER):
                root.after(0, lambda: _spawn_3d_update_robot(tag))
    except Exception:
        pass

threading.Thread(target=_check_github_updates, daemon=True).start()


PW, PH = 1085, 60
preview_label = tk.Label(preview_frame, bg="#000000", bd=1, relief="sunken")
preview_label.pack(pady=(2, 0))
err_box = tk.Text(preview_frame, height=4, bg="#2c1215", fg="#ff7b72", font=("monospace", 9), relief="flat")

main_cols = tk.Frame(root, bg="#181a1f")
main_cols.pack(fill="both", expand=True, padx=12, pady=4)
left_col = tk.Frame(main_cols, bg="#181a1f")
left_col.pack(side="left", fill="both", expand=True, padx=(0, 6))
right_col = tk.Frame(main_cols, bg="#181a1f")
right_col.pack(side="right", fill="both", expand=True, padx=(6, 0))

mode_frame = tk.LabelFrame(left_col, text=" РЕЖИМ ВИЗУАЛИЗАЦИИ ", bg="#181a1f", fg="#61afef", padx=8, pady=5)
mode_frame.pack(fill="x", pady=(0, 6))
mode_var = tk.StringVar(value=cfg["mode"])

def on_change(*_):
    cfg.update({
        "mode": mode_var.get(), "use_noctalia": noctalia_var.get(), "custom_fill": custom_fill_var.get(),
        "bottom_dim": dim_var.get(), "saturation": sat_var.get(), "gain": gain_var.get(),
        "bar_gap": int(gap_var.get()), "show_buttons": btns_var.get(), "show_peaks": peaks_var.get(),
        "line_thickness": int(thick_var.get()), "wave_smooth": int(smooth_var.get()),
        "peak_fall": fall_var.get(), "segments_count": int(segs_var.get()),
        "fl_timer_mode": fl_timer_var.get(), "fl_sharpness": fl_sharp_var.get(),
        "fl_timer_w": int(fl_tw_var.get()), "fl_meter_w": int(fl_mw_var.get()),
        "matrix_speed": mat_spd_var.get(), "reflect_size": ref_size_var.get(), "reflect_dim": ref_dim_var.get(),
        "old_display_on": old_disp_on_var.get(), "old_display": old_disp_var.get(), "old_display_tint": old_tint_var.get(),
        "oel_theme": oel_cmode_var.get(), "oel_scene": oel_scene_var.get(), "oel_color_mode": oel_cmode_var.get(),
        "oel_custom_color": oel_ccolor_var.get(), "oel_speed": oel_spd_var.get(), "oel_bass": oel_bass_var.get(),
        "oel_pixel": int(oel_px_var.get()), "oel_grid": oel_grid_var.get(),
        "oel_ticker_mode": oel_tmode_var.get(), "oel_ticker_speed": oel_tspd_var.get(),
        "retro_xp_ui": bool(retro_xp_var.get()) if "retro_xp_var" in globals() else False,
    })
    save_cfg(cfg)
    refresh_dynamic_panels()
    if "apply_ui_theme" in globals() and retro_xp_var.get(): apply_ui_theme()
    if "apply_ui_theme" in globals(): apply_ui_theme()

CATEGORY_HEADERS = {
    "oel_studio": "── Ретро ──",
    "fl_studio": "── Эквалайзеры и волны ──",
    "oel_sysmon": "── Системная панель ──",
}

for m_key, m_label in MODES:
    if not m_key or not m_label or not m_label.strip():
        continue
    if m_key in CATEGORY_HEADERS:
        tk.Label(mode_frame, text=CATEGORY_HEADERS[m_key], bg="#181a1f", fg="#5c6370", anchor="w").pack(fill="x", pady=(3, 1))
    tk.Radiobutton(mode_frame, text=m_label, variable=mode_var, value=m_key, bg="#181a1f", fg="#dcdfe4", selectcolor="#282c34", activebackground="#21252b", activeforeground="white", anchor="w", command=on_change).pack(fill="x", pady=0)

def make_stepper(parent, label_text, var, min_v, max_v, step_v, is_int=False, pady_top=3):
    row = tk.Frame(parent, bg="#181a1f")
    row.pack(fill="x", pady=(pady_top, 2))
    tk.Label(row, text=label_text, bg="#181a1f", fg="#abb2bf", anchor="w").pack(side="left", fill="x", expand=True)
    ctrl = tk.Frame(row, bg="#181a1f")
    ctrl.pack(side="right")
    fmt = lambda v: f"{int(round(v))}" if is_int else f"{v:.2f}".rstrip("0").rstrip(".") if step_v < 0.1 else f"{v:.1f}"
    lbl_val = tk.Label(ctrl, text=fmt(var.get()), bg="#21252b", fg="#e5c07b", width=6, anchor="center", padx=4, pady=1)
    def adjust(delta):
        cur = float(var.get())
        nxt = max(min_v, min(max_v, cur + delta))
        if is_int:
            nxt = int(round(nxt))
            var.set(nxt)
        else:
            nxt = round(nxt, 2)
            var.set(nxt)
        lbl_val.configure(text=fmt(nxt))
        on_change()
    tk.Button(ctrl, text=" - ", bg="#282c34", fg="white", activebackground="#3e4451", activeforeground="white", relief="flat", padx=6, pady=0, command=lambda: adjust(-step_v)).pack(side="left")
    lbl_val.pack(side="left", padx=3)
    tk.Button(ctrl, text=" + ", bg="#282c34", fg="white", activebackground="#3e4451", activeforeground="white", relief="flat", padx=6, pady=0, command=lambda: adjust(step_v)).pack(side="left")
    return row

settings_box = tk.LabelFrame(left_col, text=" НАСТРОЙКИ ", bg="#181a1f", fg="#98c379", padx=8, pady=6)
settings_box.pack(fill="x", pady=(2, 0))

gain_var, btns_var = tk.DoubleVar(value=cfg["gain"]), tk.BooleanVar(value=cfg["show_buttons"])
make_stepper(settings_box, "Чувствительность звука (1 палец):", gain_var, 0.4, 3.0, 0.1, is_int=False, pady_top=1)

bri_var = tk.IntVar(value=int(cfg.get("tb_brightness", 100)))
bri_row = tk.Frame(settings_box, bg="#181a1f")
bri_row.pack(fill="x", pady=(2, 2))
tk.Label(bri_row, text="Яркость Touch Bar:", bg="#181a1f", fg="#abb2bf", anchor="w").pack(side="left")
lbl_bri_v = tk.Label(bri_row, text=f"{bri_var.get()}%", bg="#21252b", fg="#e5c07b", width=5, anchor="center", padx=3, pady=1)
lbl_bri_v.pack(side="right")

def _on_bri_slide(val_s):
    v_i = int(round(float(val_s)))
    bri_var.set(v_i)
    lbl_bri_v.configure(text=f"{v_i}%")
    cfg["tb_brightness"] = v_i
    save_cfg(cfg)

sc_bri = tk.Scale(bri_row, from_=5, to=100, orient="horizontal", variable=bri_var, showvalue=False, bg="#181a1f", fg="#38e8ff", troughcolor="#282c34", highlightthickness=0, sliderrelief="flat", length=115, command=_on_bri_slide)
sc_bri.pack(side="right", padx=(4, 6))

scale_var = tk.DoubleVar(value=float(cfg.get("ui_scale", 1.0)))
scale_row = tk.Frame(settings_box, bg="#181a1f")
scale_row.pack(fill="x", pady=(2, 2))
tk.Label(scale_row, text="Масштаб интерфейса:", bg="#181a1f", fg="#abb2bf", anchor="w").pack(side="left", fill="x", expand=True)
scale_ctrl = tk.Frame(scale_row, bg="#181a1f")
scale_ctrl.pack(side="right")
lbl_sc = tk.Label(scale_ctrl, text="", bg="#21252b", fg="#e5c07b", width=6, anchor="center", padx=4, pady=1)

def apply_ui_scale(delta=0.0):
    sc = round(max(0.6, min(1.8, float(scale_var.get()) + delta)), 1)
    scale_var.set(sc)
    cfg["ui_scale"] = sc
    save_cfg(cfg)
    lbl_sc.configure(text=f"{int(sc * 100)}%")
    try:
        root.tk.call("tk", "scaling", sc * 1.2)
        base_sz = max(7, int(round(10 * sc)))
        for fname in ("TkDefaultFont", "TkTextFont", "TkMenuFont", "TkHeadingFont"):
            try:
                tkfont.nametofont(fname).configure(size=base_sz)
            except Exception:
                pass
        tkfont.nametofont("TkFixedFont").configure(size=max(7, int(round(9 * sc))))
        def _walk_scale(w):
            for ch in w.winfo_children():
                if isinstance(ch, tk.Button):
                    ch.configure(font=("Tahoma" if cfg.get("retro_xp_ui", False) else "sans-serif", max(7, int(round(9 * sc)))))
                _walk_scale(ch)
        _walk_scale(root)
    except Exception:
        pass

tk.Button(scale_ctrl, text=" A- ", bg="#282c34", fg="white", activebackground="#3e4451", relief="flat", padx=5, pady=0, command=lambda: apply_ui_scale(-0.1)).pack(side="left")
lbl_sc.pack(side="left", padx=3)
tk.Button(scale_ctrl, text=" A+ ", bg="#282c34", fg="white", activebackground="#3e4451", relief="flat", padx=5, pady=0, command=lambda: apply_ui_scale(0.1)).pack(side="left")
apply_ui_scale(0.0)

chk_row = tk.Frame(settings_box, bg="#181a1f")
chk_row.pack(fill="x", pady=(3, 4))
tk.Checkbutton(chk_row, text="3 медиа-кнопки справа (⏮ ⏯ ⏭)", variable=btns_var, bg="#181a1f", fg="#dcdfe4", selectcolor="#282c34", activebackground="#21252b", activeforeground="white", command=on_change).pack(side="left")

retro_xp_var = tk.BooleanVar(value=bool(cfg.get("retro_xp_ui", False)))

def apply_ui_theme():
    xp = bool(retro_xp_var.get())
    cfg["retro_xp_ui"] = xp
    save_cfg(cfg)
    bg_main = "#ECE9D8" if xp else "#181a1f"
    fg_txt = "#000000" if xp else "#dcdfe4"
    fg_hdr = "#003399" if xp else "#61afef"
    btn_bg = "#F3F2EA" if xp else "#282c34"
    btn_fg = "#000000" if xp else "#ffffff"
    rel_btn = "raised" if xp else "flat"
    bd_btn = 2 if xp else 0
    f_fam = "Tahoma" if xp else "sans-serif"
    sc = float(scale_var.get())
    b_sz = max(7, int(round(9 * sc)))

    if xp:
        if not xp_titlebar.winfo_ismapped():
            xp_titlebar.pack(fill="x", side="top", before=preview_frame)
    else:
        if xp_titlebar.winfo_ismapped():
            xp_titlebar.pack_forget()

    root.configure(bg=bg_main)
    main_cols.configure(bg=bg_main)
    left_col.configure(bg=bg_main)
    right_col.configure(bg=bg_main)

    def _paint_tree(node):
        for w in node.winfo_children():
            if w is xp_titlebar or w is preview_label:
                continue
            cls = w.winfo_class()
            if cls == "Listbox":
                w.configure(
                    bg="#FFFFFF" if xp else "#21252b",
                    fg="#000000" if xp else "#dcdfe4",
                    selectbackground="#316AC5" if xp else "#38e8ff",
                    selectforeground="#FFFFFF" if xp else "#101216",
                    relief="sunken" if xp else "flat",
                    bd=2 if xp else 1,
                    font=(f_fam, b_sz)
                )
            elif cls == "Button":
                txt_b = str(w.cget("text"))
                if "Остановить" in txt_b:
                    w.configure(bg="#D83B33" if xp else "#a93226", fg="white", relief=rel_btn, bd=bd_btn, font=(f_fam, b_sz, "bold"))
                elif "Перезапустить" in txt_b:
                    w.configure(bg="#1E5BC6" if xp else "#2471a3", fg="white", relief=rel_btn, bd=bd_btn, font=(f_fam, b_sz, "bold"))
                else:
                    w.configure(bg=btn_bg, fg=btn_fg, relief=rel_btn, bd=bd_btn, font=(f_fam, b_sz))
            elif cls in ("Checkbutton", "Radiobutton"):
                w.configure(
                    bg=bg_main,
                    fg=fg_txt,
                    selectcolor="#FFFFFF" if xp else "#282c34",
                    activebackground="#316AC5" if xp else "#21252b",
                    activeforeground="#FFFFFF",
                    highlightthickness=0,
                    font=(f_fam, b_sz)
                )
            elif cls == "Scale":
                w.configure(bg=bg_main, troughcolor="#FFFFFF" if xp else "#282c34", fg="#1E5BC6" if xp else "#38e8ff", highlightthickness=0)
            elif cls == "Labelframe":
                w.configure(bg=bg_main, fg=fg_hdr, relief="groove", bd=2, font=(f_fam, b_sz, "bold"))
            elif cls == "Frame":
                w.configure(bg=bg_main)
            elif cls == "Label":
                if w is lbl_srv_status:
                    w.configure(bg=bg_main, font=(f_fam, b_sz, "bold"))
                else:
                    cur_bg = str(w.cget("bg"))
                    is_val_box = cur_bg in ("#21252b", "#FFFFFF")
                    w.configure(
                        bg="#FFFFFF" if (xp and is_val_box) else ("#21252b" if is_val_box else bg_main),
                        fg="#000080" if (xp and is_val_box) else ("#e5c07b" if is_val_box else fg_txt),
                        relief="sunken" if (xp and is_val_box) else "flat",
                        bd=1 if (xp and is_val_box) else 0,
                        font=(f_fam, b_sz)
                    )
            _paint_tree(w)

    _paint_tree(root)
    if "_refresh_fix_btns" in globals():
        _refresh_fix_btns()
    if "_update_oled_ui" in globals():
        _update_oled_ui()

xp_row = tk.Frame(settings_box, bg="#181a1f")
xp_row.pack(fill="x", pady=(1, 3))
tk.Checkbutton(xp_row, text="🪟 Ретро-интерфейс (стиль Windows XP)", variable=retro_xp_var, bg="#181a1f", fg="#61afef", selectcolor="#282c34", activebackground="#21252b", activeforeground="white", command=apply_ui_theme).pack(side="left")

def _toggle_eco_fps():
    cur = int(cfg.get("target_fps", 60))
    nxt = 30 if cur > 30 else 60
    cfg["target_fps"] = nxt
    save_cfg(cfg)
    _refresh_fix_btns()

# Отдельный блок: Защита OLED и автопереключение в тишине / от батареи
oled_box = tk.LabelFrame(left_col, text=" УПРАВЛЕНИЕ TOUCH BAR ", bg="#181a1f", fg="#e5c07b", padx=8, pady=6)
oled_box.pack(fill="x", pady=(6, 0))

IDLE_MODES = [("sysmon", "Системный монитор"), ("off", "Выкл")]

def _cycle_idle_mode():
    cur = cfg.get("idle_mode", "sysmon")
    keys = [k for k, _ in IDLE_MODES]
    nxt = keys[(keys.index(cur) + 1) % len(keys)] if cur in keys else "sysmon"
    cfg["idle_mode"] = nxt
    save_cfg(cfg)
    _update_oled_ui()

row_act = tk.Frame(oled_box, bg="#181a1f")
row_act.pack(fill="x", pady=(1, 3))
tk.Label(row_act, text="Режим тачбара пока нет звука:", bg="#181a1f", fg="#abb2bf", anchor="w").pack(side="left")
btn_idle_mode = tk.Button(row_act, text="Системный монитор", bg="#252830", fg="#55ff88", relief="flat", padx=8, pady=2, command=_cycle_idle_mode)
btn_idle_mode.pack(side="right")

idle_delay_var = tk.IntVar(value=int(cfg.get("idle_delay", 12)))
bat_eco_var = tk.BooleanVar(value=bool(cfg.get("auto_bat_eco", True)))

def _on_oled_step(*_):
    cfg["idle_delay"] = int(idle_delay_var.get())
    cfg["oled_pixel_shift"] = bool(pixel_shift_var.get())
    cfg["auto_bat_eco"] = bool(bat_eco_var.get())
    save_cfg(cfg)

def _make_oled_stepper(parent, title, var, mn, mx, st_v, suffix):
    r = tk.Frame(parent, bg="#181a1f")
    r.pack(fill="x", pady=2)
    tk.Label(r, text=title, bg="#181a1f", fg="#abb2bf", anchor="w").pack(side="left", fill="x", expand=True)
    c = tk.Frame(r, bg="#181a1f")
    c.pack(side="right")
    lv = tk.Label(c, text=f"{var.get()}{suffix}", bg="#21252b", fg="#e5c07b", width=6, anchor="center", padx=4, pady=1)
    def _adj(d):
        nv = max(mn, min(mx, int(var.get()) + d))
        var.set(nv)
        lv.configure(text=f"{nv}{suffix}")
        _on_oled_step()
    tk.Button(c, text=" - ", bg="#282c34", fg="white", relief="flat", padx=6, pady=0, command=lambda: _adj(-st_v)).pack(side="left")
    lv.pack(side="left", padx=3)
    tk.Button(c, text=" + ", bg="#282c34", fg="white", relief="flat", padx=6, pady=0, command=lambda: _adj(st_v)).pack(side="left")

_make_oled_stepper(oled_box, "Таймер тишины (сек):", idle_delay_var, 5, 120, 5, "с")
pixel_shift_var = tk.BooleanVar(value=bool(cfg.get("oled_pixel_shift", True)))
tk.Checkbutton(oled_box, text="Защита от выгорания (не рекомендуется отключать)", variable=pixel_shift_var, bg="#181a1f", fg="#dcdfe4", selectcolor="#282c34", activebackground="#21252b", activeforeground="white", command=_on_oled_step).pack(anchor="w", pady=(2, 2))

row_bat = tk.Frame(oled_box, bg="#181a1f")
row_bat.pack(fill="x", pady=(3, 0))
tk.Checkbutton(row_bat, text="Авто эко лок 30 FPS от АКБ", variable=bat_eco_var, bg="#181a1f", fg="#dcdfe4", selectcolor="#282c34", activebackground="#21252b", activeforeground="white", command=_on_oled_step).pack(side="left")

def _update_oled_ui():
    _xp_o = bool(retro_xp_var.get()) if "retro_xp_var" in globals() else False
    im_cur = cfg.get("idle_mode", "sysmon")
    im_lbl = dict(IDLE_MODES).get(im_cur, "Системный монитор")
    btn_idle_mode.config(
        text=f"💤 {im_lbl}",
        bg="#F3F2EA" if _xp_o else "#282c34",
        fg="#000000" if _xp_o else ("#55ff88" if im_cur == "sysmon" else "#abb2bf"),
        relief="raised" if _xp_o else "flat",
        bd=2 if _xp_o else 0
    )

_update_oled_ui()

btn_fps = tk.Button(chk_row, text="60 FPS", bg="#252830", fg="#55ccff", relief="flat", padx=8, pady=2, command=_toggle_eco_fps)
btn_fps.pack(side="right")

def _sys_cmd(cmd):
    subprocess.run(["pkexec", "sh", "-c", cmd], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    _refresh_fix_btns()

grid_fix = tk.Frame(settings_box, bg="#181a1f")
grid_fix.pack(fill="x", pady=(2, 4))
grid_fix.columnconfigure(0, weight=1, uniform="fcol")
grid_fix.columnconfigure(1, weight=1, uniform="fcol")

btn_auto = tk.Button(grid_fix, text="Автозагрузка: ...", bg="#252830", fg="#e0e0e0", relief="flat", padx=6, pady=4,
                     command=lambda: _sys_cmd("systemctl is-enabled -q tb-visualizer.service && systemctl disable tb-visualizer.service || systemctl enable tb-visualizer.service"))
btn_auto.grid(row=0, column=0, sticky="ew", padx=(0, 3), pady=2)

btn_sleep = tk.Button(grid_fix, text="Фикс сна T1/T2: ...", bg="#252830", fg="#e0e0e0", relief="flat", padx=6, pady=4,
                      command=lambda: _sys_cmd('if [ -f /usr/lib/systemd/system-sleep/tb-visualizer-resume ]; then rm -f /usr/lib/systemd/system-sleep/tb-visualizer-resume; else printf "#!/bin/sh\n[ \"$1\" = \"post\" ] && sleep 6 && systemctl restart tb-visualizer.service\n" > /usr/lib/systemd/system-sleep/tb-visualizer-resume && chmod +x /usr/lib/systemd/system-sleep/tb-visualizer-resume; fi'))
btn_sleep.grid(row=0, column=1, sticky="ew", padx=(3, 0), pady=2)

btn_wd = tk.Button(grid_fix, text="Watchdog сбоев: ...", bg="#252830", fg="#e0e0e0", relief="flat", padx=6, pady=4,
                   command=lambda: _sys_cmd("if [ -f /etc/systemd/system/tb-visualizer.service.d/restart.conf ]; then rm -f /etc/systemd/system/tb-visualizer.service.d/restart.conf; else mkdir -p /etc/systemd/system/tb-visualizer.service.d && printf '[Service]\nRestart=always\nRestartSec=2\n' > /etc/systemd/system/tb-visualizer.service.d/restart.conf; fi; systemctl daemon-reload"))
btn_wd.grid(row=1, column=0, sticky="ew", padx=(0, 3), pady=2)

btn_unfreeze = tk.Button(grid_fix, text="🔄 Сброс / Разморозить", bg="#2a2d36", fg="#ffcc55", relief="flat", padx=6, pady=4,
                         command=lambda: _sys_cmd("systemctl restart tb-visualizer.service"))
btn_unfreeze.grid(row=1, column=1, sticky="ew", padx=(3, 0), pady=2)

srv_row = tk.Frame(settings_box, bg="#181a1f")
srv_row.pack(fill="x", pady=(3, 0))
srv_row.columnconfigure(0, weight=1, uniform="scol")
srv_row.columnconfigure(1, weight=1, uniform="scol")

def toggle_service():
    act = subprocess.run(["systemctl", "is-active", "tb-visualizer.service"], capture_output=True, text=True).stdout.strip() == "active"
    _sys_cmd("systemctl stop tb-visualizer.service" if act else "systemctl start tb-visualizer.service")

def restart_service():
    _sys_cmd("systemctl restart tb-visualizer.service")

def _toggle_srv_and_refresh():
    toggle_service()
    _refresh_fix_btns()

def _restart_srv_and_refresh():
    restart_service()
    _refresh_fix_btns()

tk.Button(srv_row, text="⏹ Остановить / Запустить", bg="#a93226", fg="white", activebackground="#c0392b", relief="flat", pady=5, command=_toggle_srv_and_refresh).grid(row=0, column=0, sticky="ew", padx=(0, 3))
tk.Button(srv_row, text="🔄 Перезапустить визуализатор", bg="#2471a3", fg="white", activebackground="#2980b9", relief="flat", pady=5, command=_restart_srv_and_refresh).grid(row=0, column=1, sticky="ew", padx=(3, 0))

def _refresh_fix_btns():
    en = subprocess.run(["systemctl", "is-enabled", "-q", "tb-visualizer.service"]).returncode == 0
    act = subprocess.run(["systemctl", "is-active", "-q", "tb-visualizer.service"]).returncode == 0
    sl = os.path.exists("/usr/lib/systemd/system-sleep/tb-visualizer-resume")
    wd = os.path.exists("/etc/systemd/system/tb-visualizer.service.d/restart.conf")
    fps_v = int(cfg.get("target_fps", 60))
    btn_auto.config(text=f"Автозагрузка: {'ВКЛ' if en else 'ВЫКЛ'}", fg="#55ff88" if en else "#ff6666")
    btn_sleep.config(text=f"Фикс сна T1/T2: {'ВКЛ' if sl else 'ВЫКЛ'}", fg="#55ff88" if sl else "#ff6666")
    btn_wd.config(text=f"Watchdog сбоев: {'ВКЛ' if wd else 'ВЫКЛ'}", fg="#55ff88" if wd else "#ff6666")
    btn_fps.config(text=f"⚡ {'Эконом (30 FPS)' if fps_v <= 30 else 'Лок 60 FPS'}", fg="#ffdd55" if fps_v <= 30 else "#55ccff")
    _is_xp = bool(retro_xp_var.get()) if "retro_xp_var" in globals() else False
    lbl_srv_status.config(
        text="● Служба активна" if act else "● Служба остановлена",
        bg="#ECE9D8" if _is_xp else "#181a1f",
        fg=("#008000" if _is_xp else "#55ff88") if act else ("#CC0000" if _is_xp else "#ff6666")
    )
    if _is_xp:
        for _b in (btn_auto, btn_sleep, btn_wd, btn_unfreeze, btn_fps):
            _b.config(fg="#000000", bg="#F3F2EA", relief="raised", bd=2)
    else:
        btn_unfreeze.config(fg="#e5c07b", bg="#282c34", relief="flat", bd=0)
        for _b in (btn_auto, btn_sleep, btn_wd, btn_fps):
            _b.config(bg="#282c34", relief="flat", bd=0)


_refresh_fix_btns()

dyn_container = tk.LabelFrame(right_col, text=" ПАРАМЕТРЫ ВЫБРАННОГО РЕЖИМА ", bg="#181a1f", fg="#e5c07b", padx=10, pady=8)
dyn_container.pack(fill="both", expand=True)

noctalia_var = tk.BooleanVar(value=cfg["use_noctalia"])
custom_fill_var = tk.BooleanVar(value=cfg["custom_fill"])
dim_var = tk.DoubleVar(value=cfg["bottom_dim"])
sat_var = tk.DoubleVar(value=cfg["saturation"])
gap_var = tk.IntVar(value=cfg["bar_gap"])
peaks_var = tk.BooleanVar(value=cfg["show_peaks"])
thick_var = tk.IntVar(value=cfg["line_thickness"])
smooth_var = tk.IntVar(value=cfg["wave_smooth"])
fall_var = tk.DoubleVar(value=cfg["peak_fall"])
segs_var = tk.IntVar(value=cfg["segments_count"])
fl_timer_var = tk.StringVar(value=cfg["fl_timer_mode"])
fl_sharp_var = tk.DoubleVar(value=cfg["fl_sharpness"])
fl_tw_var = tk.IntVar(value=cfg["fl_timer_w"])
fl_mw_var = tk.IntVar(value=cfg["fl_meter_w"])
mat_spd_var = tk.DoubleVar(value=cfg["matrix_speed"])
ref_size_var = tk.DoubleVar(value=float(cfg.get("reflect_size", 0.4)))
ref_dim_var = tk.DoubleVar(value=float(cfg.get("reflect_dim", 0.35)))

def pick_color(key, btn):
    c = colorchooser.askcolor(initialcolor=cfg[key])[1]
    if c:
        cfg[key] = c
        btn.configure(text=c)
        save_cfg(cfg)

pnl_fl = tk.Frame(dyn_container, bg="#181a1f")
tk.Label(pnl_fl, text="Источник таймера слева:", bg="#181a1f", fg="#abb2bf").pack(anchor="w")
tk.Radiobutton(pnl_fl, text="Время текущего трека (сброс на 0:00:00 при новой песне)", variable=fl_timer_var, value="track", bg="#181a1f", fg="white", selectcolor="#282c34", command=on_change).pack(anchor="w")
tk.Radiobutton(pnl_fl, text="Текущие системные часы (Ч:ММ:СС)", variable=fl_timer_var, value="clock", bg="#181a1f", fg="white", selectcolor="#282c34", command=on_change).pack(anchor="w", pady=(0, 8))
for lbl, var, f_v, t_v, res_v, is_i in [
    ("Резкость зубцов осциллограммы:", fl_sharp_var, 0.2, 2.0, 0.1, False),
    ("Падение пиков Peak Meter:", fall_var, 0.3, 3.5, 0.1, False),
    ("Ширина блока таймера (px):", fl_tw_var, 220, 360, 4, True),
    ("Ширина блока Peak Meter (px):", fl_mw_var, 240, 520, 10, True),
]:
    make_stepper(pnl_fl, lbl, var, f_v, t_v, res_v, is_int=is_i)

pnl_colors = tk.Frame(dyn_container, bg="#181a1f")
tk.Checkbutton(pnl_colors, text="Брать основной цвет из Noctalia", variable=noctalia_var, bg="#181a1f", fg="#dcdfe4", selectcolor="#282c34", command=on_change).pack(anchor="w")
c_row1 = tk.Frame(pnl_colors, bg="#181a1f")
c_row1.pack(fill="x", pady=4)
tk.Label(c_row1, text="Основной цвет:", bg="#181a1f", fg="#abb2bf").pack(side="left")
btn_c1 = tk.Button(c_row1, text=cfg["color"], bg="#282c34", fg="white", relief="flat", width=12)
btn_c1.configure(command=lambda: pick_color("color", btn_c1))
btn_c1.pack(side="right")
make_stepper(pnl_colors, "Насыщенность цвета:", sat_var, 0.1, 1.0, 0.05, is_int=False)

pnl_wave = tk.Frame(dyn_container, bg="#181a1f")
c_row2 = tk.Frame(pnl_wave, bg="#181a1f")
c_row2.pack(fill="x", pady=4)
tk.Label(c_row2, text="Цвет линии контура:", bg="#181a1f", fg="#abb2bf").pack(side="left")
btn_c2 = tk.Button(c_row2, text=cfg["line_color"], bg="#282c34", fg="white", relief="flat", width=12)
btn_c2.configure(command=lambda: pick_color("line_color", btn_c2))
btn_c2.pack(side="right")
tk.Checkbutton(pnl_wave, text="Свой отдельный цвет заливки под волной", variable=custom_fill_var, bg="#181a1f", fg="#dcdfe4", selectcolor="#282c34", command=on_change).pack(anchor="w")
c_row3 = tk.Frame(pnl_wave, bg="#181a1f")
c_row3.pack(fill="x", pady=4)
tk.Label(c_row3, text="Цвет заливки:", bg="#181a1f", fg="#abb2bf").pack(side="left")
btn_c3 = tk.Button(c_row3, text=cfg["fill_color"], bg="#282c34", fg="white", relief="flat", width=12)
btn_c3.configure(command=lambda: pick_color("fill_color", btn_c3))
btn_c3.pack(side="right")
make_stepper(pnl_wave, "Толщина линии (px):", thick_var, 1, 6, 1, is_int=True)
make_stepper(pnl_wave, "Плавность волны:", smooth_var, 1, 6, 1, is_int=True)


pnl_reflect = tk.Frame(dyn_container, bg="#181a1f")
make_stepper(pnl_reflect, "Размер нижнего отражения:", ref_size_var, 0.0, 1.0, 0.05, is_int=False)
make_stepper(pnl_reflect, "Яркость нижнего отражения:", ref_dim_var, 0.05, 0.9, 0.05, is_int=False)
pnl_bars = tk.Frame(dyn_container, bg="#181a1f")
make_stepper(pnl_bars, "Зазор между полосками (px):", gap_var, 1, 14, 1, is_int=True)
tk.Checkbutton(pnl_bars, text="Белые падающие пики", variable=peaks_var, bg="#181a1f", fg="#dcdfe4", selectcolor="#282c34", command=on_change).pack(anchor="w", pady=4)
make_stepper(pnl_bars, "Скорость падения пиков:", fall_var, 0.3, 3.5, 0.1, is_int=False)

pnl_segs = tk.Frame(dyn_container, bg="#181a1f")
make_stepper(pnl_segs, "Количество сегментов Hi-Fi:", segs_var, 5, 20, 1, is_int=True)

pnl_matrix = tk.Frame(dyn_container, bg="#181a1f")
make_stepper(pnl_matrix, "Скорость цифрового дождя:", mat_spd_var, 0.3, 3.0, 0.1, is_int=False)

pnl_oel = tk.LabelFrame(dyn_container, text=" PIONEER / CARROZZERIA OEL (25 СЦЕН) ", bg="#181a1f", fg="#00e5ff", padx=8, pady=6)
OEL_LIST = [
    ("oel_demo", "00. Авто-демо микс (все 25 сцен)"),
    ("oel_dolphins", "01. Pioneer: Дельфины (прыжки и волны)"),
    ("oel_highway", "02. Pioneer: Ночное шоссе (перспектива)"),
    ("oel_starfield", "03. Pioneer: Звёздный гиперпрыжок"),
    ("oel_city", "04. Pioneer: Ночной мегаполис (башни)"),
    ("oel_f1", "05. Pioneer: Формула-1 (гоночная трасса)"),
    ("oel_heli", "06. Pioneer: Вертолёт над заливом"),
    ("oel_train", "07. Pioneer: Экспресс Синкансэн и Фудзи"),
    ("oel_aquarium", "08. Pioneer: Подводный мир и пузырьки"),
    ("oel_jet_hud", "09. Pioneer: Авиагоризонт и HUD истребителя"),
    ("oel_sphere", "10. Carrozzeria: 3D-Глобус (вращение)"),
    ("oel_cube", "11. Carrozzeria: 3D-Куб в перспективе"),
    ("oel_tunnel", "12. Carrozzeria: Туннель гиперскорости"),
    ("oel_terrain", "13. Carrozzeria: 3D-Ландшафт гор"),
    ("oel_horses", "14. Kenwood: Скачущие лошади"),
    ("oel_shuttle", "15. Kenwood: Старт космического шаттла"),
    ("oel_satellite", "16. Kenwood: Спутник на орбите Земли"),
    ("oel_lightning", "17. Sony Xplod: Плазменные молнии"),
    ("oel_atom", "18. Sony Xplod: Атомный реактор"),
    ("oel_sonar", "19. Sony Xplod: Ударная волна (Sonar)"),
    ("oel_vu_meter", "20. Alpine: Стрелочные VU-метры"),
    ("oel_speedo", "21. Alpine: Спидометр и тахометр"),
    ("oel_surfer", "22. JVC: Серфер в трубе волны"),
    ("oel_pyramids", "23. JVC: 3D-Пирамиды эквалайзера"),
    ("oel_arcade", "24. Retro Arcade: Истребитель и астероиды"),
]
oel_scene_var = tk.StringVar(value=cfg.get("oel_scene", "oel_dolphins"))
oel_cmode_var = tk.StringVar(value=cfg.get("oel_color_mode", "orig"))
oel_ccolor_var = tk.StringVar(value=cfg.get("oel_custom_color", "#00e5ff"))
oel_spd_var = tk.DoubleVar(value=float(cfg.get("oel_speed", 1.0)))
oel_bass_var = tk.DoubleVar(value=float(cfg.get("oel_bass", 1.0)))
oel_px_var = tk.IntVar(value=int(cfg.get("oel_pixel", 3)))
oel_grid_var = tk.DoubleVar(value=float(cfg.get("oel_grid", 0.14)))

tk.Label(pnl_oel, text="Выберите ретро-анимацию (1 из 25):", bg="#181a1f", fg="#abb2bf").pack(anchor="w")
oel_lb = tk.Listbox(pnl_oel, height=7, bg="#21252b", fg="#00e5ff", selectbackground="#00e5ff", selectforeground="#181a1f", exportselection=False)
oel_lb.pack(fill="x", pady=(2, 6))
for idx_s, (sid, sname) in enumerate(OEL_LIST):
    oel_lb.insert(tk.END, sname)
    if sid == oel_scene_var.get():
        oel_lb.selection_set(idx_s)
        oel_lb.see(idx_s)
def on_oel_lb(_ev=None):
    sel = oel_lb.curselection()
    if sel:
        oel_scene_var.set(OEL_LIST[sel[0]][0])
        on_change()
oel_lb.bind("<<ListboxSelect>>", on_oel_lb)
ALL_OEL = list(OEL_LIST)
def reload_oel_list(sel_id=None):
    global ALL_OEL
    ALL_OEL = list(OEL_LIST) + list_custom_scenes()
    oel_lb.delete(0, tk.END)
    cur = sel_id or oel_scene_var.get()
    for i, (sid, sname) in enumerate(ALL_OEL):
        oel_lb.insert(tk.END, sname)
        if sid == cur:
            oel_lb.selection_set(i)
            oel_lb.see(i)
def on_oel_lb2(_ev=None):
    s = oel_lb.curselection()
    if s and s[0] < len(ALL_OEL):
        oel_scene_var.set(ALL_OEL[s[0]][0])
        on_change()
oel_lb.bind("<<ListboxSelect>>", on_oel_lb2)
reload_oel_list()

def add_custom_oel():
    from tkinter import filedialog
    paths = filedialog.askopenfilenames(title="Выберите GIF, видео или фото", filetypes=[("Анимации/Видео/Фото", "*.gif *.mp4 *.webm *.mkv *.avi *.mov *.webp *.png *.jpg *.jpeg"), ("Все файлы", "*.*")])
    if paths:
        last = None
        for p in paths:
            last = import_custom_file(p)
        oel_scene_var.set(last)
        reload_oel_list(last)
        on_change()

def del_custom_oel():
    cur = oel_scene_var.get()
    if str(cur).startswith("custom:") and delete_custom_scene(cur):
        oel_scene_var.set("oel_dolphins")
        reload_oel_list("oel_dolphins")
        on_change()

oel_c_row = tk.Frame(pnl_oel, bg="#181a1f")
oel_c_row.pack(fill="x", pady=(0, 6))
tk.Button(oel_c_row, text="+ Добавить свою (GIF/Видео/Фото)...", bg="#282c34", fg="#98c379", relief="flat", command=add_custom_oel).pack(side="left", fill="x", expand=True, padx=(0, 4))
tk.Button(oel_c_row, text="Удалить", bg="#282c34", fg="#e06c75", relief="flat", command=del_custom_oel).pack(side="right")

tk.Label(pnl_oel, text="Цвет этой анимации:", bg="#181a1f", fg="#abb2bf").pack(anchor="w")
oel_c_row = tk.Frame(pnl_oel, bg="#181a1f")
oel_c_row.pack(fill="x", pady=(2, 4))
for cv, cl in [("orig", "Оригинал"), ("wallpaper", "Цвет обоев"), ("custom", "Свой цвет")]:
    tk.Radiobutton(oel_c_row, text=cl, variable=oel_cmode_var, value=cv, bg="#181a1f", fg="#dcdfe4", selectcolor="#282c34", command=on_change).pack(side="left", padx=(0, 8))
def pick_oel_custom():
    from tkinter import colorchooser
    c = colorchooser.askcolor(color=oel_ccolor_var.get(), title="Цвет люминофора OEL")[1]
    if c:
        oel_ccolor_var.set(c)
        oel_cmode_var.set("custom")
        on_change()
tk.Button(oel_c_row, text="Палитра...", bg="#282c34", fg="#00e5ff", relief="flat", command=pick_oel_custom).pack(side="right")

make_stepper(pnl_oel, "Скорость анимации сцены:", oel_spd_var, 0.2, 3.0, 0.1, is_int=False)
make_stepper(pnl_oel, "Реакция на басы (0 = автономно):", oel_bass_var, 0.0, 2.0, 0.1, is_int=False)
make_stepper(pnl_oel, "Размер пикселей OEL матрицы:", oel_px_var, 2, 5, 1, is_int=True)
oel_tmode_var = tk.StringVar(value=cfg.get("oel_ticker_mode", "always"))
oel_tspd_var = tk.DoubleVar(value=float(cfg.get("oel_ticker_speed", 22.0)))
tk.Label(pnl_oel, text="Бегущая строка трека (Pioneer RDS/OEL):", bg="#181a1f", fg="#abb2bf").pack(anchor="w", pady=(4, 0))
oel_t_row = tk.Frame(pnl_oel, bg="#181a1f")
oel_t_row.pack(fill="x", pady=(2, 4))
for tv, tl in [("always", "Всегда"), ("on_change", "При смене трека"), ("off", "Выкл.")]:
    tk.Radiobutton(oel_t_row, text=tl, variable=oel_tmode_var, value=tv, bg="#181a1f", fg="#dcdfe4", selectcolor="#282c34", command=on_change).pack(side="left", padx=(0, 8))
make_stepper(pnl_oel, "Скорость бегущей строки:", oel_tspd_var, 8.0, 50.0, 2.0, is_int=False)
make_stepper(pnl_oel, "Подсветка неактивных точек:", oel_grid_var, 0.0, 0.5, 0.02, is_int=False)

pnl_old_disp = tk.LabelFrame(dyn_container, text=" ЭФФЕКТЫ ЭКРАНА ", bg="#181a1f", fg="#56b6c2", padx=8, pady=6)
old_disp_on_var = tk.BooleanVar(value=bool(cfg.get("old_display_on", True)))
old_disp_var = tk.DoubleVar(value=float(cfg.get("old_display", 0.45)))
old_tint_var = tk.StringVar(value=cfg.get("old_display_tint", "vfd_green"))

tk.Checkbutton(pnl_old_disp, text="Включить эффект старого экрана (усилитель / VFD)", variable=old_disp_on_var, bg="#181a1f", fg="#dcdfe4", selectcolor="#282c34", command=on_change).pack(anchor="w")
crt_effect_var = tk.BooleanVar(value=bool(cfg.get("crt_effect", False)))
crt_int_var = tk.IntVar(value=int(cfg.get("crt_intensity", 55)))

def _on_crt_change(*_):
    cfg["crt_effect"] = bool(crt_effect_var.get())
    cfg["crt_intensity"] = int(crt_int_var.get())
    save_cfg(cfg)

crt_row = tk.Frame(pnl_old_disp, bg="#181a1f")
crt_row.pack(fill="x", pady=(1, 4))
tk.Checkbutton(crt_row, text="📺 Эффект ЭЛТ-монитора (CRT сканлайны + RGB)", variable=crt_effect_var, bg="#181a1f", fg="#61afef", selectcolor="#282c34", activebackground="#21252b", activeforeground="white", command=_on_crt_change).pack(side="left")

crt_ctrl = tk.Frame(crt_row, bg="#181a1f")
crt_ctrl.pack(side="right")
lbl_crt_v = tk.Label(crt_ctrl, text=f"{crt_int_var.get()}%", bg="#21252b", fg="#e5c07b", width=5, anchor="center", padx=3, pady=1)
def _adj_crt(d):
    nv = max(15, min(100, int(crt_int_var.get()) + d))
    crt_int_var.set(nv)
    lbl_crt_v.configure(text=f"{nv}%")
    _on_crt_change()
tk.Button(crt_ctrl, text=" - ", bg="#282c34", fg="white", relief="flat", padx=5, pady=0, command=lambda: _adj_crt(-10)).pack(side="left")
lbl_crt_v.pack(side="left", padx=2)
tk.Button(crt_ctrl, text=" + ", bg="#282c34", fg="white", relief="flat", padx=5, pady=0, command=lambda: _adj_crt(10)).pack(side="left")
make_stepper(pnl_old_disp, "Яркость проступающих элементов:", old_disp_var, 0.05, 1.0, 0.05, is_int=False)

tint_row = tk.Frame(pnl_old_disp, bg="#181a1f")
tint_row.pack(fill="x", pady=(4, 0))
for t_val, t_lbl in [("vfd_green", "VFD Зелёный"), ("amber", "Янтарный"), ("lcd_blue", "LCD Синий"), ("graphite", "Графит")]:
    tk.Radiobutton(tint_row, text=t_lbl, variable=old_tint_var, value=t_val, bg="#181a1f", fg="#dcdfe4", selectcolor="#282c34", command=on_change).pack(side="left", padx=(0, 6))

pnl_classic = tk.LabelFrame(dyn_container, text=" КЛАССИЧЕСКИЙ TOUCH BAR ", bg="#181a1f", fg="#61afef", padx=8, pady=6)
tb_fn_var = tk.BooleanVar(value=bool(cfg.get("tb_fn_layer", False)))
def _on_tb_fn_chg():
    cfg["tb_fn_layer"] = bool(tb_fn_var.get())
    save_cfg(cfg)
tk.Label(pnl_classic, text="Активная раскладка клавиш:", bg="#181a1f", fg="#abb2bf").pack(anchor="w", pady=(0, 3))
tk.Radiobutton(pnl_classic, text="Control Strip (Яркость, Подсветка, Медиа, Звук + Esc)", variable=tb_fn_var, value=False, bg="#181a1f", fg="#dcdfe4", selectcolor="#282c34", command=_on_tb_fn_chg).pack(anchor="w", pady=1)
tk.Radiobutton(pnl_classic, text="Функциональные клавиши (F1 – F12 + Esc)", variable=tb_fn_var, value=True, bg="#181a1f", fg="#dcdfe4", selectcolor="#282c34", command=_on_tb_fn_chg).pack(anchor="w", pady=1)
tk.Label(pnl_classic, text="Нажатие на плитку fn на Touch Bar мгновенно переключает раскладки.", bg="#181a1f", fg="#7f848e", wraplength=340, justify="left").pack(anchor="w", pady=(8, 2))

pnl_retro_sub = tk.LabelFrame(dyn_container, text=" ПАРАМЕТРЫ РЕТРО-СЦЕНЫ ", bg="#181a1f", fg="#00e5ff", padx=8, pady=6)
tk.Label(pnl_retro_sub, text="Цветовая схема:", bg="#181a1f", fg="#abb2bf").pack(anchor="w")
r_col_row = tk.Frame(pnl_retro_sub, bg="#181a1f")
r_col_row.pack(fill="x", pady=(2, 6))
for cv, cl in [("orig", "Оригинал"), ("wallpaper", "Цвет обоев"), ("custom", "Свой цвет")]:
    tk.Radiobutton(r_col_row, text=cl, variable=oel_cmode_var, value=cv, bg="#181a1f", fg="#dcdfe4", selectcolor="#282c34", command=on_change).pack(side="left", padx=(0, 8))
make_stepper(pnl_retro_sub, "Скорость анимации:", oel_spd_var, 0.2, 3.0, 0.1, is_int=False)
make_stepper(pnl_retro_sub, "Реакция на басы (0 = автономно):", oel_bass_var, 0.0, 2.5, 0.1, is_int=False)
tk.Label(pnl_retro_sub, text="Бегущая строка трека:", bg="#181a1f", fg="#abb2bf").pack(anchor="w", pady=(4, 0))
r_tk_row = tk.Frame(pnl_retro_sub, bg="#181a1f")
r_tk_row.pack(fill="x", pady=(2, 4))
for tv, tl in [("always", "Всегда"), ("on_change", "При смене трека"), ("off", "Выкл.")]:
    tk.Radiobutton(r_tk_row, text=tl, variable=oel_tmode_var, value=tv, bg="#181a1f", fg="#dcdfe4", selectcolor="#282c34", command=on_change).pack(side="left", padx=(0, 8))
make_stepper(pnl_retro_sub, "Скорость бегущей строки:", oel_tspd_var, 8.0, 50.0, 2.0, is_int=False)

pnl_sysmon_info = tk.LabelFrame(dyn_container, text=" СИСТЕМНЫЙ МОНИТОР ", bg="#181a1f", fg="#56b6c2", padx=8, pady=6)
tk.Label(pnl_sysmon_info, text="Отображает загрузку CPU по ядрам, частоту, занятую память RAM, температуру датчиков и заряд аккумулятора в реальном времени.", bg="#181a1f", fg="#abb2bf", wraplength=340, justify="left").pack(anchor="w", pady=2)

pnl_sw_gap = tk.Frame(dyn_container, bg="#181a1f")
make_stepper(pnl_sw_gap, "Зазор между полосками (px):", gap_var, 1, 14, 1, is_int=True)

pnl_classic = tk.LabelFrame(dyn_container, text=" КЛАССИЧЕСКИЙ TOUCH BAR ", bg="#181a1f", fg="#61afef", padx=8, pady=6)
tb_fn_var = tk.BooleanVar(value=bool(cfg.get("tb_fn_layer", False)))
def _on_tb_fn_chg():
    cfg["tb_fn_layer"] = bool(tb_fn_var.get())
    save_cfg(cfg)
tk.Label(pnl_classic, text="Активная раскладка клавиш:", bg="#181a1f", fg="#abb2bf").pack(anchor="w", pady=(0, 3))
tk.Radiobutton(pnl_classic, text="Control Strip (Яркость, Подсветка, Медиа, Звук + Esc)", variable=tb_fn_var, value=False, bg="#181a1f", fg="#dcdfe4", selectcolor="#282c34", command=_on_tb_fn_chg).pack(anchor="w", pady=1)
tk.Radiobutton(pnl_classic, text="Функциональные клавиши (F1 – F12 + Esc)", variable=tb_fn_var, value=True, bg="#181a1f", fg="#dcdfe4", selectcolor="#282c34", command=_on_tb_fn_chg).pack(anchor="w", pady=1)
tk.Label(pnl_classic, text="Нажатие на плитку fn на Touch Bar мгновенно переключает раскладки.", bg="#181a1f", fg="#7f848e", wraplength=340, justify="left").pack(anchor="w", pady=(8, 2))

pnl_retro_sub = tk.LabelFrame(dyn_container, text=" ПАРАМЕТРЫ РЕТРО-СЦЕНЫ ", bg="#181a1f", fg="#00e5ff", padx=8, pady=6)
tk.Label(pnl_retro_sub, text="Цветовая схема:", bg="#181a1f", fg="#abb2bf").pack(anchor="w")
r_col_row = tk.Frame(pnl_retro_sub, bg="#181a1f")
r_col_row.pack(fill="x", pady=(2, 6))
for cv, cl in [("orig", "Оригинал"), ("wallpaper", "Цвет обоев"), ("custom", "Свой цвет")]:
    tk.Radiobutton(r_col_row, text=cl, variable=oel_cmode_var, value=cv, bg="#181a1f", fg="#dcdfe4", selectcolor="#282c34", command=on_change).pack(side="left", padx=(0, 8))
make_stepper(pnl_retro_sub, "Скорость анимации:", oel_spd_var, 0.2, 3.0, 0.1, is_int=False)
make_stepper(pnl_retro_sub, "Реакция на басы (0 = автономно):", oel_bass_var, 0.0, 2.5, 0.1, is_int=False)
tk.Label(pnl_retro_sub, text="Бегущая строка трека:", bg="#181a1f", fg="#abb2bf").pack(anchor="w", pady=(4, 0))
r_tk_row = tk.Frame(pnl_retro_sub, bg="#181a1f")
r_tk_row.pack(fill="x", pady=(2, 4))
for tv, tl in [("always", "Всегда"), ("on_change", "При смене трека"), ("off", "Выкл.")]:
    tk.Radiobutton(r_tk_row, text=tl, variable=oel_tmode_var, value=tv, bg="#181a1f", fg="#dcdfe4", selectcolor="#282c34", command=on_change).pack(side="left", padx=(0, 8))
make_stepper(pnl_retro_sub, "Скорость бегущей строки:", oel_tspd_var, 8.0, 50.0, 2.0, is_int=False)

pnl_sysmon_info = tk.LabelFrame(dyn_container, text=" СИСТЕМНЫЙ МОНИТОР ", bg="#181a1f", fg="#56b6c2", padx=8, pady=6)
tk.Label(pnl_sysmon_info, text="Отображает загрузку CPU по ядрам, частоту, занятую память RAM, температуру датчиков и заряд аккумулятора в реальном времени.", bg="#181a1f", fg="#abb2bf", wraplength=340, justify="left").pack(anchor="w", pady=2)

pnl_sw_gap = tk.Frame(dyn_container, bg="#181a1f")
make_stepper(pnl_sw_gap, "Зазор между полосками (px):", gap_var, 1, 14, 1, is_int=True)

def refresh_dynamic_panels():
    for pnl in (pnl_fl, pnl_colors, pnl_wave, pnl_reflect, pnl_bars, pnl_segs, pnl_matrix, pnl_oel, pnl_classic, pnl_retro_sub, pnl_sysmon_info, pnl_sw_gap, pnl_old_disp):
        pnl.pack_forget()
    m = mode_var.get()
    show_old_disp = True
    if m == "touchbar_classic":
        pnl_classic.pack(fill="x")
        show_old_disp = False
    elif m == "fl_studio":
        pnl_fl.pack(fill="x")
    elif m == "smooth_wave":
        pnl_colors.pack(fill="x")
        pnl_wave.pack(fill="x", pady=(8, 0))
    elif m in ("neon_pulse", "center_wave"):
        pnl_colors.pack(fill="x")
        pnl_wave.pack(fill="x", pady=(8, 0))
        pnl_reflect.pack(fill="x", pady=(8, 0))
    elif m == "cyber_matrix":
        pnl_colors.pack(fill="x")
        pnl_matrix.pack(fill="x", pady=(8, 0))
    elif m == "segments":
        pnl_colors.pack(fill="x")
        pnl_bars.pack(fill="x", pady=(8, 0))
        pnl_segs.pack(fill="x", pady=(8, 0))
    elif m == "oel_studio":
        pnl_oel.pack(fill="x")
    elif m in ("oel_300zx", "oel_cassette", "oel_winamp", "oel_hotline"):
        pnl_retro_sub.pack(fill="x")
    elif m == "oel_sysmon":
        pnl_sysmon_info.pack(fill="x")
    elif m == "synthwave":
        pnl_sw_gap.pack(fill="x")
    elif m == "fire_eq":
        pnl_bars.pack(fill="x")
    else:
        pnl_colors.pack(fill="x")
        pnl_bars.pack(fill="x", pady=(8, 0))
    if show_old_disp:
        pnl_old_disp.pack(fill="x", pady=(10, 0))

refresh_dynamic_panels()
if "apply_ui_theme" in globals() and retro_xp_var.get(): apply_ui_theme()

def update_live_preview():
    try:
        err_text = ""
        if os.path.exists(ERR_PATH):
            err_text = open(ERR_PATH, "r", encoding="utf-8", errors="ignore").read().strip()
        else:
            st = "active" if VIRTUAL_MODE else subprocess.run(["systemctl", "is-active", "tb-visualizer.service"], capture_output=True, text=True).stdout.strip()
            if st in ("failed", "inactive"):
                logs = subprocess.run(["journalctl", "-u", "tb-visualizer.service", "-n", "6", "--no-pager", "-o", "cat"], capture_output=True, text=True).stdout.strip()
                err_text = f"Служба tb-visualizer.service остановлена ({st}):\n{logs}"
        if err_text:
            if not err_box.winfo_ismapped(): err_box.pack(fill="x", pady=(6, 0))
            err_box.delete("1.0", "end")
            err_box.insert("1.0", err_text); err_box.see("end")
        elif err_box.winfo_ismapped():
            err_box.pack_forget()

        if preview_enabled.get() and os.path.exists("/dev/shm/tb_preview.bin"):
            raw = np.fromfile("/dev/shm/tb_preview.bin", dtype=np.uint32)
            if raw.size == 2170 * 60:
                img_2d = np.rot90(raw.reshape((2170, 60)), k=1)
                scaled = img_2d[(np.arange(PH) * 60 // PH)[:, None], (np.arange(PW) * 2170 // PW)[None, :]]
                rgb = np.empty((PH, PW, 3), dtype=np.uint8)
                rgb[..., 0], rgb[..., 1], rgb[..., 2] = (scaled >> 16) & 0xFF, (scaled >> 8) & 0xFF, scaled & 0xFF
                tk_img = tk.PhotoImage(data=f"P6 {PW} {PH} 255\n".encode("ascii") + rgb.tobytes(), format="PPM")
                preview_label.configure(image=tk_img)
                preview_label.image = tk_img
    except Exception as ex:
        if not err_box.winfo_ismapped(): err_box.pack(fill="x", pady=(6, 0))
        err_box.delete("1.0", "end")
        err_box.insert("1.0", f"Ошибка предпросмотра GUI: {ex}")
    root.after(45, update_live_preview)

root.after(100, update_live_preview)

apply_ui_theme()
apply_ui_theme()

import re as _re_g, time as _tm_g
_m_s = _re_g.search(r'(\w+)\s*=\s*tk\.LabelFrame\([^)]*НАСТРОЙКИ', open(__file__, encoding="utf-8").read())
_s_box = globals()[_m_s.group(1)] if _m_s else None

def _find_w(parent, cls, substr):
    for w in parent.winfo_children():
        if isinstance(w, cls) and substr in str(w.cget("text")):
            return w
        res = _find_w(w, cls, substr)
        if res is not None:
            return res
    return None

_cfg_cur = load_cfg() if "load_cfg" in globals() else {}
bright_sens_var = tk.DoubleVar(value=float(_cfg_cur.get("bright_sens", 1.0)))
auto_hide_var = tk.BooleanVar(value=bool(_cfg_cur.get("auto_hide_btns", False)))

_orig_on_change = globals().get("on_change")
def _wrapped_on_change(*a):
    if callable(_orig_on_change):
        _orig_on_change(*a)
    try:
        p_c = "/var/lib/touchbar-visualizer/config.json"
        d_c = json.loads(open(p_c, encoding="utf-8").read()) if os.path.exists(p_c) else {}
        d_c["bright_sens"] = round(float(bright_sens_var.get()), 1)
        d_c["auto_hide_btns"] = bool(auto_hide_var.get())
        open(p_c, "w", encoding="utf-8").write(json.dumps(d_c, indent=2, ensure_ascii=False))
    except Exception:
        pass
globals()["on_change"] = _wrapped_on_change

_chk_bat = _find_w(oled_box, tk.Checkbutton, "30 FPS")
if _chk_bat is not None:
    _chk_bat.pack_forget()

if _s_box is not None:
    _chk_media = _find_w(_s_box, tk.Checkbutton, "медиа-кнопки")
    if _chk_media is not None:
        _chk_media.pack_forget()
    _lbl_g = _find_w(_s_box, tk.Label, "Чувствительность звука")
    _gain_row = _lbl_g.master if _lbl_g is not None else None
    _xp_w = _find_w(_s_box, tk.Checkbutton, "Ретро-интерфейс")

    row_bs = tk.Frame(_s_box, bg="#181a1f")
    tk.Label(row_bs, text="Чувствительность яркости (2 пальца):", bg="#181a1f", fg="#abb2bf", anchor="w").pack(side="left")
    def _adj_bs(d):
        v = round(max(0.3, min(2.5, float(bright_sens_var.get()) + d)), 1)
        bright_sens_var.set(v)
        lbl_bs_val.config(text=f"{v:.1f}")
        _wrapped_on_change()
    tk.Button(row_bs, text="+", bg="#282c34", fg="#dcdfe4", relief="flat", width=2, command=lambda: _adj_bs(0.1)).pack(side="right", padx=(2, 0))
    lbl_bs_val = tk.Label(row_bs, text=f"{bright_sens_var.get():.1f}", bg="#181a1f", fg="#61afef", width=4)
    lbl_bs_val.pack(side="right", padx=2)
    tk.Button(row_bs, text="−", bg="#282c34", fg="#dcdfe4", relief="flat", width=2, command=lambda: _adj_bs(-0.1)).pack(side="right", padx=(0, 2))
    if _gain_row is not None and _gain_row.master is _s_box:
        row_bs.pack(fill="x", pady=2, after=_gain_row)
    else:
        row_bs.pack(fill="x", pady=2)

    if _chk_bat is not None:
        _new_bat = tk.Checkbutton(_s_box, text="Авто эко лок 30 FPS от АКБ", variable=_chk_bat.cget("variable"), bg="#181a1f", fg="#dcdfe4", selectcolor="#282c34", activebackground="#21252b", activeforeground="white", command=_wrapped_on_change)
        if _xp_w is not None and _xp_w.master is _s_box:
            _new_bat.pack(anchor="w", pady=(2, 2), before=_xp_w)
        else:
            _new_bat.pack(anchor="w", pady=(2, 2))

    if _chk_media is not None:
        _new_med = tk.Checkbutton(oled_box, text="3 медиа-кнопки справа (⏮ ⏯ ⏭)", variable=_chk_media.cget("variable"), bg="#181a1f", fg="#dcdfe4", selectcolor="#282c34", activebackground="#21252b", activeforeground="white", command=_wrapped_on_change)
        _new_med.pack(anchor="w", pady=(2, 1))

    _chk_ah = tk.Checkbutton(oled_box, text="Автоскрытие медиа-кнопок в тишине (возврат по тапу)", variable=auto_hide_var, bg="#181a1f", fg="#dcdfe4", selectcolor="#282c34", activebackground="#21252b", activeforeground="white", command=_wrapped_on_change)
    _chk_ah.pack(anchor="w", pady=(1, 2))

if DEBUG_MODE:
    dbg_box = tk.LabelFrame(root, text=" КОНСОЛЬ ОТЛАДКИ (TB --DEBUG) ", bg="#181a1f", fg="#38e8ff", padx=8, pady=6)
    dbg_box.pack(fill="x", padx=10, pady=(0, 8))
    lbl_res_tot = tk.Label(dbg_box, text="ИТОГО: CPU 0.0% | RAM 0.0 МБ | GPU 0.0%", bg="#151820", fg="#38e8ff", font=("Monospace", 8, "bold"), anchor="w", padx=6, pady=2)
    lbl_res_tot.pack(fill="x")
    lbl_res_procs = tk.Label(dbg_box, text="Движок: -- | Cava: -- | Студия: --", bg="#151820", fg="#abb2bf", font=("Monospace", 8), anchor="w", padx=6, pady=2)
    lbl_res_procs.pack(fill="x")
    _prev_cpu_ticks = {"t": _tm_g.monotonic(), "procs": {}}
    def _poll_dbg_resources():
        if not dbg_box.winfo_exists():
            return
        try:
            now_t = _tm_g.monotonic()
            dt = max(0.2, now_t - _prev_cpu_ticks["t"])
            hz = os.sysconf(os.sysconf_names["SC_CLK_TCK"])
            page_kb = os.sysconf("SC_PAGESIZE") / 1024.0
            v_cpu = v_ram = c_cpu = c_ram = g_cpu = g_ram = 0.0
            my_pid = os.getpid()
            for entry in os.listdir("/proc"):
                if not entry.isdigit():
                    continue
                pid_i = int(entry)
                try:
                    cmd_raw = open(f"/proc/{pid_i}/cmdline", "rb").read().replace(b"\x00", b" ").decode("utf-8", "ignore").strip()
                except Exception:
                    continue
                if not cmd_raw:
                    continue
                role = "vis" if "tb-visualizer.py" in cmd_raw else ("cava" if cmd_raw.split()[0].endswith("cava") else ("gui" if (pid_i == my_pid or "tb-gui.py" in cmd_raw) else None))
                if role is None:
                    continue
                try:
                    p_r = (int(open(f"/proc/{pid_i}/statm").read().split()[1]) * page_kb) / 1024.0
                except Exception:
                    p_r = 0.0
                try:
                    st = open(f"/proc/{pid_i}/stat").read().split(")")[-1].split()
                    tk_now = int(st[11]) + int(st[12])
                except Exception:
                    tk_now = None
                tk_old = _prev_cpu_ticks["procs"].get(pid_i)
                p_c = ((tk_now - tk_old) / hz / dt * 100.0) if (tk_now is not None and tk_old is not None and tk_now >= tk_old) else 0.0
                if tk_now is not None:
                    _prev_cpu_ticks["procs"][pid_i] = tk_now
                if role == "vis":
                    v_cpu += p_c; v_ram += p_r
                elif role == "cava":
                    c_cpu += p_c; c_ram += p_r
                elif role == "gui":
                    g_cpu += p_c; g_ram += p_r
            _prev_cpu_ticks["t"] = now_t
            lbl_res_tot.config(text=f"ИТОГО: CPU {v_cpu+c_cpu+g_cpu:.1f}% | RAM {v_ram+c_ram+g_ram:.1f} МБ | GPU 0.0%")
            lbl_res_procs.config(text=f"Движок: {v_cpu:.1f}% / {v_ram:.1f}МБ  |  Cava: {c_cpu:.1f}% / {c_ram:.1f}МБ  |  Студия: {g_cpu:.1f}% / {g_ram:.1f}МБ")
        except Exception:
            pass
        root.after(1500, _poll_dbg_resources)
    root.after(400, _poll_dbg_resources)

if VIRTUAL_MODE:
    import atexit as _atexit_v
    _v_proc = subprocess.Popen(["/usr/bin/python3", "/usr/lib/touchbar-visualizer/tb-visualizer.py", "--virtual"])
    _atexit_v.register(lambda: _v_proc.terminate() if _v_proc.poll() is None else None)


hide_delay_var = tk.IntVar(value=int(_cfg_cur.get("hide_btns_delay", 10)))
tb_fn_var = tk.BooleanVar(value=bool(_cfg_cur.get("tb_fn_layer", False)))

_prev_wrap = globals()["on_change"]
def _on_change_v2(*a):
    _prev_wrap(*a)
    try:
        p_c = "/var/lib/touchbar-visualizer/config.json"
        d_c = json.loads(open(p_c, encoding="utf-8").read()) if os.path.exists(p_c) else {}
        d_c["hide_btns_delay"] = int(hide_delay_var.get())
        d_c["tb_fn_layer"] = bool(tb_fn_var.get())
        open(p_c, "w", encoding="utf-8").write(json.dumps(d_c, indent=2, ensure_ascii=False))
    except Exception:
        pass
globals()["on_change"] = _on_change_v2

if _s_box is not None:
    _b_bat2 = _find_w(_s_box, tk.Checkbutton, "Авто эко лок 30 FPS")
    _xp_w2 = _find_w(_s_box, tk.Checkbutton, "Ретро-интерфейс")
    if _b_bat2 is not None and _xp_w2 is not None:
        _b_bat2.pack_forget()
        _b_bat2.pack(anchor="w", pady=(2, 4), before=_xp_w2)

row_hd = tk.Frame(oled_box, bg="#181a1f")
tk.Label(row_hd, text="Скрывать кнопки через (сек):", bg="#181a1f", fg="#abb2bf", anchor="w").pack(side="left")
def _adj_hd(d):
    v = max(2, min(60, int(hide_delay_var.get()) + d))
    hide_delay_var.set(v)
    lbl_hd_val.config(text=f"{v}с")
    _on_change_v2()
tk.Button(row_hd, text="+", bg="#282c34", fg="#dcdfe4", relief="flat", width=2, command=lambda: _adj_hd(1)).pack(side="right", padx=(2, 0))
lbl_hd_val = tk.Label(row_hd, text=f"{hide_delay_var.get()}с", bg="#181a1f", fg="#61afef", width=4)
lbl_hd_val.pack(side="right", padx=2)
tk.Button(row_hd, text="−", bg="#282c34", fg="#dcdfe4", relief="flat", width=2, command=lambda: _adj_hd(-1)).pack(side="right", padx=(0, 2))

def _sync_ah_vis(*a):
    if auto_hide_var.get():
        row_hd.pack(fill="x", pady=(1, 3))
    else:
        row_hd.pack_forget()
auto_hide_var.trace_add("write", _sync_ah_vis)
_sync_ah_vis()

_orig_upd_p = globals().get("update_mode_params")
def _upd_params_v2(*a):
    if callable(_orig_upd_p):
        _orig_upd_p(*a)
    try:
        if mode_var.get() == "touchbar_classic":
            for w in params_inner.winfo_children():
                w.destroy()
            tk.Label(params_inner, text="КЛАССИЧЕСКИЙ TOUCH BAR", bg="#181a1f", fg="#61afef", font=("Sans", 9, "bold"), anchor="w").pack(fill="x", pady=(2, 6))
            tk.Label(params_inner, text="Активная раскладка клавиш:", bg="#181a1f", fg="#abb2bf", anchor="w").pack(fill="x", pady=(0, 2))
            tk.Radiobutton(params_inner, text="Control Strip (Яркость, Подсветка, Медиа, Звук + Esc)", variable=tb_fn_var, value=False, bg="#181a1f", fg="#dcdfe4", selectcolor="#282c34", activebackground="#21252b", activeforeground="white", command=_on_change_v2).pack(anchor="w", pady=1)
            tk.Radiobutton(params_inner, text="Функциональные клавиши (F1 – F12 + Esc)", variable=tb_fn_var, value=True, bg="#181a1f", fg="#dcdfe4", selectcolor="#282c34", activebackground="#21252b", activeforeground="white", command=_on_change_v2).pack(anchor="w", pady=1)
            tk.Label(params_inner, text="Нажатие на плитку fn на Touch Bar мгновенно переключает раскладки.", bg="#181a1f", fg="#7f848e", wraplength=340, justify="left", anchor="w").pack(fill="x", pady=(8, 2))
    except Exception:
        pass
globals()["update_mode_params"] = _upd_params_v2

root.mainloop()
