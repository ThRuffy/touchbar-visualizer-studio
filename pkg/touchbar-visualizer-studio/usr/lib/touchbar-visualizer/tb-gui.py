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
    ("oel_hotline", "Hotline Miami (пальмы, город и спорткар)"),
    ("fl_studio", "FL Studio (Таймер + Осциллограмма + Peak Meter)"),
    ("bars", "Классические столбики"),
    ("mirror_bars", "Симметричные столбики (от центра)"),
    ("segments", "Сегментированные блоки (Hi-Fi)"),
    ("fire_bars", "Fire Equalizer (огненный тепловой спектр)"),
    ("smooth_wave", "Гладкая волна (непрерывная линия)"),
    ("neon_pulse", "Neon Pulse (волна с зеркальным отражением)"),
    ("center_wave", "Волна от центра (звуковая дорожка)"),
    ("synthwave", "Retro Synthwave (ретро-сетка 80-х)"),
    ("cyber_matrix", "Cyber Matrix (цифровой дождь от басов)"),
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
    if not has_tb_drm:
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

preview_frame = tk.LabelFrame(root, text=" ЖИВОЙ ПРЕДПРОСМОТР TOUCH BAR (1:1) ", bg="#181a1f", fg="#abb2bf", font=("sans-serif", 9, "bold"), padx=8, pady=5)
preview_frame.pack(fill="x", padx=12, pady=(8, 4))

preview_enabled = tk.BooleanVar(value=True)
prev_hdr = tk.Frame(preview_frame, bg="#181a1f")
prev_hdr.pack(fill="x", pady=(0, 3))

lbl_srv_status = tk.Label(prev_hdr, text="● Служба активна", bg="#181a1f", fg="#55ff88", font=("sans-serif", 9, "bold"))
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

btn_prev_toggle = tk.Button(prev_hdr, text="👁 Скрыть превью", bg="#282c34", fg="#dcdfe4", font=("sans-serif", 9), relief="flat", padx=8, pady=2, command=toggle_preview)
btn_prev_toggle.pack(side="right")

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

mode_frame = tk.LabelFrame(left_col, text=" РЕЖИМ ВИЗУАЛИЗАЦИИ ", bg="#181a1f", fg="#61afef", font=("sans-serif", 9, "bold"), padx=8, pady=5)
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
    })
    save_cfg(cfg)
    refresh_dynamic_panels()

CATEGORY_HEADERS = {
    "oel_studio": "── Ретро-техника и авто 80-х ──",
    "fl_studio": "── Эквалайзеры и волны ──",
    "synthwave": "── Киберпанк и матрица ──",
}

for m_key, m_label in MODES:
    if not m_key or not m_label or not m_label.strip():
        continue
    if m_key in CATEGORY_HEADERS:
        tk.Label(mode_frame, text=CATEGORY_HEADERS[m_key], bg="#181a1f", fg="#5c6370", font=("sans-serif", 8, "bold"), anchor="w").pack(fill="x", pady=(3, 1))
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

settings_box = tk.LabelFrame(left_col, text=" НАСТРОЙКИ ", bg="#181a1f", fg="#98c379", font=("sans-serif", 9, "bold"), padx=8, pady=6)
settings_box.pack(fill="x", pady=(2, 0))

gain_var, btns_var = tk.DoubleVar(value=cfg["gain"]), tk.BooleanVar(value=cfg["show_buttons"])
make_stepper(settings_box, "Чувствительность звука (Gain):", gain_var, 0.4, 3.0, 0.1, is_int=False, pady_top=1)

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
    except Exception:
        pass

tk.Button(scale_ctrl, text=" A- ", bg="#282c34", fg="white", activebackground="#3e4451", relief="flat", padx=5, pady=0, command=lambda: apply_ui_scale(-0.1)).pack(side="left")
lbl_sc.pack(side="left", padx=3)
tk.Button(scale_ctrl, text=" A+ ", bg="#282c34", fg="white", activebackground="#3e4451", relief="flat", padx=5, pady=0, command=lambda: apply_ui_scale(0.1)).pack(side="left")
apply_ui_scale(0.0)

chk_row = tk.Frame(settings_box, bg="#181a1f")
chk_row.pack(fill="x", pady=(3, 4))
tk.Checkbutton(chk_row, text="3 медиа-кнопки справа (⏮ ⏯ ⏭)", variable=btns_var, bg="#181a1f", fg="#dcdfe4", selectcolor="#282c34", activebackground="#21252b", activeforeground="white", command=on_change).pack(side="left")

def _toggle_eco_fps():
    cur = int(cfg.get("target_fps", 60))
    nxt = 30 if cur > 30 else 60
    cfg["target_fps"] = nxt
    save_cfg(cfg)
    _refresh_fix_btns()

btn_fps = tk.Button(chk_row, text="60 FPS", bg="#252830", fg="#55ccff", font=("sans-serif", 8, "bold"), relief="flat", padx=8, pady=2, command=_toggle_eco_fps)
btn_fps.pack(side="right")

def _sys_cmd(cmd):
    subprocess.run(["pkexec", "sh", "-c", cmd], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    _refresh_fix_btns()

grid_fix = tk.Frame(settings_box, bg="#181a1f")
grid_fix.pack(fill="x", pady=(2, 4))
grid_fix.columnconfigure(0, weight=1, uniform="fcol")
grid_fix.columnconfigure(1, weight=1, uniform="fcol")

btn_auto = tk.Button(grid_fix, text="Автозагрузка: ...", bg="#252830", fg="#e0e0e0", font=("sans-serif", 8), relief="flat", padx=6, pady=4,
                     command=lambda: _sys_cmd("systemctl is-enabled -q tb-visualizer.service && systemctl disable tb-visualizer.service || systemctl enable tb-visualizer.service"))
btn_auto.grid(row=0, column=0, sticky="ew", padx=(0, 3), pady=2)

btn_sleep = tk.Button(grid_fix, text="Фикс сна T1/T2: ...", bg="#252830", fg="#e0e0e0", font=("sans-serif", 8), relief="flat", padx=6, pady=4,
                      command=lambda: _sys_cmd('if [ -f /usr/lib/systemd/system-sleep/tb-visualizer-resume ]; then rm -f /usr/lib/systemd/system-sleep/tb-visualizer-resume; else printf "#!/bin/sh\n[ \"$1\" = \"post\" ] && sleep 6 && systemctl restart tb-visualizer.service\n" > /usr/lib/systemd/system-sleep/tb-visualizer-resume && chmod +x /usr/lib/systemd/system-sleep/tb-visualizer-resume; fi'))
btn_sleep.grid(row=0, column=1, sticky="ew", padx=(3, 0), pady=2)

btn_wd = tk.Button(grid_fix, text="Watchdog сбоев: ...", bg="#252830", fg="#e0e0e0", font=("sans-serif", 8), relief="flat", padx=6, pady=4,
                   command=lambda: _sys_cmd("if [ -f /etc/systemd/system/tb-visualizer.service.d/restart.conf ]; then rm -f /etc/systemd/system/tb-visualizer.service.d/restart.conf; else mkdir -p /etc/systemd/system/tb-visualizer.service.d && printf '[Service]\nRestart=always\nRestartSec=2\n' > /etc/systemd/system/tb-visualizer.service.d/restart.conf; fi; systemctl daemon-reload"))
btn_wd.grid(row=1, column=0, sticky="ew", padx=(0, 3), pady=2)

btn_unfreeze = tk.Button(grid_fix, text="🔄 Сброс / Разморозить", bg="#2a2d36", fg="#ffcc55", font=("sans-serif", 8), relief="flat", padx=6, pady=4,
                         command=lambda: _sys_cmd("systemctl restart tb-visualizer.service"))
btn_unfreeze.grid(row=1, column=1, sticky="ew", padx=(3, 0), pady=2)

srv_row = tk.Frame(settings_box, bg="#181a1f")
srv_row.pack(fill="x", pady=(3, 0))
srv_row.columnconfigure(0, weight=1, uniform="scol")
srv_row.columnconfigure(1, weight=1, uniform="scol")

def _toggle_srv_and_refresh():
    toggle_service()
    _refresh_fix_btns()

def _restart_srv_and_refresh():
    restart_service()
    _refresh_fix_btns()

tk.Button(srv_row, text="⏹ Остановить / Запустить", bg="#a93226", fg="white", activebackground="#c0392b", font=("sans-serif", 8, "bold"), relief="flat", pady=5, command=_toggle_srv_and_refresh).grid(row=0, column=0, sticky="ew", padx=(0, 3))
tk.Button(srv_row, text="🔄 Перезапустить визуализатор", bg="#2471a3", fg="white", activebackground="#2980b9", font=("sans-serif", 8, "bold"), relief="flat", pady=5, command=_restart_srv_and_refresh).grid(row=0, column=1, sticky="ew", padx=(3, 0))

def _refresh_fix_btns():
    en = subprocess.run(["systemctl", "is-enabled", "-q", "tb-visualizer.service"]).returncode == 0
    act = subprocess.run(["systemctl", "is-active", "-q", "tb-visualizer.service"]).returncode == 0
    sl = os.path.exists("/usr/lib/systemd/system-sleep/tb-visualizer-resume")
    wd = os.path.exists("/etc/systemd/system/tb-visualizer.service.d/restart.conf")
    fps_v = int(cfg.get("target_fps", 60))
    btn_auto.config(text=f"Автозагрузка: {'ВКЛ' if en else 'ВЫКЛ'}", fg="#55ff88" if en else "#ff6666")
    btn_sleep.config(text=f"Фикс сна T1/T2: {'ВКЛ' if sl else 'ВЫКЛ'}", fg="#55ff88" if sl else "#ff6666")
    btn_wd.config(text=f"Watchdog сбоев: {'ВКЛ' if wd else 'ВЫКЛ'}", fg="#55ff88" if wd else "#ff6666")
    btn_fps.config(text=f"⚡ {'Эконом (30 FPS)' if fps_v <= 30 else 'Макс. (60 FPS)'}", fg="#ffdd55" if fps_v <= 30 else "#55ccff")
    lbl_srv_status.config(text="● Служба активна" if act else "● Служба остановлена", fg="#55ff88" if act else "#ff6666")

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

pnl_old_disp = tk.LabelFrame(dyn_container, text=" СТАРЫЙ ДИСПЛЕЙ (НЕАКТИВНЫЕ ЭЛЕМЕНТЫ) ", bg="#181a1f", fg="#56b6c2", padx=8, pady=6)
old_disp_on_var = tk.BooleanVar(value=bool(cfg.get("old_display_on", True)))
old_disp_var = tk.DoubleVar(value=float(cfg.get("old_display", 0.45)))
old_tint_var = tk.StringVar(value=cfg.get("old_display_tint", "vfd_green"))

tk.Checkbutton(pnl_old_disp, text="Включить эффект старого экрана (усилитель / VFD)", variable=old_disp_on_var, bg="#181a1f", fg="#dcdfe4", selectcolor="#282c34", command=on_change).pack(anchor="w")
make_stepper(pnl_old_disp, "Яркость проступающих элементов:", old_disp_var, 0.05, 1.0, 0.05, is_int=False)

tint_row = tk.Frame(pnl_old_disp, bg="#181a1f")
tint_row.pack(fill="x", pady=(4, 0))
for t_val, t_lbl in [("vfd_green", "VFD Зелёный"), ("amber", "Янтарный"), ("lcd_blue", "LCD Синий"), ("graphite", "Графит")]:
    tk.Radiobutton(tint_row, text=t_lbl, variable=old_tint_var, value=t_val, bg="#181a1f", fg="#dcdfe4", selectcolor="#282c34", command=on_change).pack(side="left", padx=(0, 6))

def refresh_dynamic_panels():
    for pnl in (pnl_fl, pnl_colors, pnl_wave, pnl_reflect, pnl_bars, pnl_segs, pnl_matrix, pnl_oel):
        pnl.pack_forget()
    m = mode_var.get()
    if m == "fl_studio":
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
    elif m.startswith("oel_"):
        pnl_oel.pack(fill="x")
        pass
    elif m in ("fire_eq", "synthwave"):
        pnl_bars.pack(fill="x")
    else:
        pnl_colors.pack(fill="x")
        pnl_bars.pack(fill="x", pady=(8, 0))
    pnl_old_disp.pack_forget()
    pnl_old_disp.pack(fill="x", pady=(10, 0))

refresh_dynamic_panels()

def update_live_preview():
    try:
        err_text = ""
        if os.path.exists(ERR_PATH):
            err_text = open(ERR_PATH, "r", encoding="utf-8", errors="ignore").read().strip()
        else:
            st = subprocess.run(["systemctl", "is-active", "tb-visualizer.service"], capture_output=True, text=True).stdout.strip()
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

root.mainloop()
