from oel_addon import render_touchbar_classic, get_tb_classic_buttons, render_osd_slider
import os as _os_boot, time as _t_boot
try:
    _up_s = float(open("/proc/uptime").read().split()[0])
    if _up_s < 25.0 and not _os_boot.path.exists("/dev/shm/tb_boot_restarted"):
        open("/dev/shm/tb_boot_restarted", "w").write("1")
        _t_boot.sleep(4.0)
        _os_boot._exit(0)
except Exception:
    pass
import select as _sel_tb
import os, sys, time, json, fcntl, ctypes, signal, struct, colorsys, traceback, subprocess
import numpy as np
sys.path.insert(0, '/usr/lib/touchbar-visualizer')
from oel_addon import render_pioneer_oel
import threading
_PC_CACHE = {"txt": "", "pos": 0.0, "len": 0.0, "t": 0.0}
def _pc_worker():
    while True:
        try:
            out = subprocess.check_output(["playerctl", "metadata", "--format", "{{artist}} - {{title}}|{{position}}|{{mpris:length}}"], stderr=subprocess.DEVNULL, timeout=0.4).decode("utf-8", "ignore").strip()
            parts = out.split("|")
            _PC_CACHE["txt"] = parts[0] if len(parts) > 0 else ""
            _PC_CACHE["pos"] = float(parts[1]) / 1e6 if len(parts) > 1 and parts[1].isdigit() else 0.0
            _PC_CACHE["len"] = float(parts[2]) / 1e6 if len(parts) > 2 and parts[2].isdigit() else 0.0
        except Exception:
            _PC_CACHE["txt"] = ""
        time.sleep(0.45)
threading.Thread(target=_pc_worker, daemon=True).start()
W, H = 60, 2170
BARS = 60
def get_active_session():
    try:
        for uid_str in sorted(os.listdir("/run/user")):
            if uid_str.isdigit() and int(uid_str) >= 1000:
                import pwd
                pw = pwd.getpwuid(int(uid_str))
                return pw.pw_name, uid_str, pw.pw_dir
    except Exception:
        pass
    return "qwlff", "1000", "/home/qwlff"
ACTIVE_USER, ACTIVE_UID, ACTIVE_HOME = get_active_session()
CFG_PATH = os.path.join(ACTIVE_HOME, ".config/tb-visualizer.json")
ERR_PATH = "/dev/shm/tb_error.log"
DEFAULT_CFG = {
    "mode": "fl_studio", "use_noctalia": True, "color": "#00e5ff", "line_color": "#ffffff",
    "custom_fill": False, "fill_color": "#006688", "bottom_dim": 1.0, "saturation": 0.55,
    "gain": 1.2, "bar_gap": 5, "show_buttons": True, "show_peaks": False,
    "line_thickness": 2, "wave_smooth": 2, "peak_fall": 1.2, "segments_count": 12,
    "fl_timer_mode": "track", "fl_sharpness": 1.0, "fl_timer_w": 262, "fl_meter_w": 365, "matrix_speed": 1.0, "reflect_size": 0.4, "reflect_dim": 0.35, "old_display_on": True, "old_display": 0.45, "old_display_tint": "vfd_green",
}
def load_cfg():
    cfg = dict(DEFAULT_CFG)
    try:
        if os.path.exists(CFG_PATH):
            cfg.update(json.load(open(CFG_PATH, "r", encoding="utf-8")))
    except Exception:
        pass
    return cfg
def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4)) if len(h) == 6 else (0, 229, 255)
def rgb_to_u32(r, g, b):
    return ((int(np.clip(r, 0, 255)) & 0xFF) << 16) | ((int(np.clip(g, 0, 255)) & 0xFF) << 8) | (int(np.clip(b, 0, 255)) & 0xFF)
def get_noctalia_color(fallback_hex):
    for p in (os.path.join(ACTIVE_HOME, ".local/state/noctalia/colors.json"), os.path.join(ACTIVE_HOME, ".cache/noctalia/colors.json"), os.path.join(ACTIVE_HOME, ".config/noctalia/colors.json")):
        try:
            if os.path.exists(p):
                data = json.load(open(p, "r", encoding="utf-8"))
                for key in ("primary", "accent", "color4", "color6"):
                    val = data.get(key) or data.get("colors", {}).get(key)
                    if isinstance(val, str) and val.startswith("#") and len(val) == 7:
                        return val
        except Exception:
            pass
    return fallback_hex
def find_appletbdrm():
    for name in sorted(os.listdir("/sys/class/drm")):
        uevent = f"/sys/class/drm/{name}/device/uevent"
        if os.path.exists(uevent) and "appletbdrm" in open(uevent).read():
            dev = f"/dev/dri/{name}"
            if os.path.exists(dev):
                return dev
    return "/dev/dri/card0"
def write_cava_conf(gain=1.2):
    with open("/run/tb_cava.conf", "w") as f:
        f.write(f"[general]\nframerate = 28\nbars = {BARS}\nsensitivity = {int(gain * 100)}\n[input]\nmethod = pipewire\nsource = auto\n[output]\nmethod = raw\nraw_target = /dev/stdout\ndata_format = binary\nbit_format = 8bit\n")
def draw_media_buttons(fb, vis_H, style_fl=False):
    is_300zx = (getattr(draw_media_buttons, "cur_mode", "") == "oel_300zx")
    zone_start = vis_H + 4
    zone_w = H - zone_start - 4
    if zone_w < 60:
        return
    if is_300zx:
        fb[vis_H:H, :] = rgb_to_u32(2, 18, 7)
        fb[vis_H:H:3, 2:W-2:3] = rgb_to_u32(6, 40, 16)
        fb[vis_H:H, 0] = rgb_to_u32(18, 220, 92)
        fb[vis_H:H, W - 1] = rgb_to_u32(18, 220, 92)
        fb[vis_H, :] = rgb_to_u32(35, 255, 120)
        fb[vis_H + 1, :] = rgb_to_u32(8, 90, 36)
        fb[H - 1, :] = rgb_to_u32(18, 220, 92)
    gap = 4
    single_w = (zone_w - gap * 2) // 3
    fg = rgb_to_u32(65, 255, 135) if is_300zx else 0xE6E9ED
    for b_idx in range(3):
        by0 = zone_start + b_idx * (single_w + gap)
        bw = single_w if b_idx < 2 else (H - 4 - by0)
        if is_300zx:
            fb[by0:by0 + bw, 4:W - 4] = rgb_to_u32(3, 26, 10)
            fb[by0:by0 + bw:2, 5:W - 5:2] = rgb_to_u32(6, 46, 18)
            c_brd = rgb_to_u32(20, 235, 98)
            c_in = rgb_to_u32(8, 105, 42)
            fb[by0:by0 + bw, 3] = fb[by0:by0 + bw, W - 4] = c_brd
            fb[by0, 3:W - 3] = fb[by0 + bw - 1, 3:W - 3] = c_brd
            fb[by0 + 2:by0 + bw - 2, 5] = fb[by0 + 2:by0 + bw - 2, W - 6] = c_in
            fb[by0 + 2, 5:W - 5] = fb[by0 + bw - 3, 5:W - 5] = c_in
            fb[by0 + 5:by0 + 8, W - 9:W - 7] = rgb_to_u32(255, 165, 25) if b_idx == 1 else rgb_to_u32(15, 175, 70)
            fb[by0 + bw - 8:by0 + bw - 5, 7:10] = rgb_to_u32(15, 175, 70)
        elif style_fl:
            fb[by0:by0 + bw, 4:W - 4] = 0x1A1F23
            fb[by0:by0 + bw, 3] = 0x4A5158
            fb[by0:by0 + bw, W - 4] = 0x4A5158
            fb[by0, 3:W - 3] = 0x4A5158
            fb[by0 + bw - 1, 3:W - 3] = 0x4A5158
        cy, cx = by0 + bw // 2, W // 2
        if b_idx == 0:
            fb[cy - 11:cy - 8, cx - 8:cx + 9] = fg
            for k in range(11):
                fb[cy - 6 + k, cx - k // 2:cx + k // 2 + 1] = fg
        elif b_idx == 1:
            for k in range(11):
                fb[cy - 10 + k, cx - (10 - k) // 2:cx + (10 - k) // 2 + 1] = fg
            fb[cy + 4:cy + 7, cx - 8:cx + 9] = fg
            fb[cy + 9:cy + 12, cx - 8:cx + 9] = fg
        elif b_idx == 2:
            for k in range(11):
                fb[cy - 10 + k, cx - (10 - k) // 2:cx + (10 - k) // 2 + 1] = fg
            fb[cy + 3:cy + 6, cx - 8:cx + 9] = fg
def _set_tb_osd(kind, pct):
    try:
        os.makedirs("/dev/shm/tb_logs", exist_ok=True)
        open("/dev/shm/tb_logs/osd.json", "w").write(json.dumps({"kind": kind, "pct": int(pct), "t": time.time()}))
    except Exception:
        pass
def _read_bright_pct():
    try:
        cur = int(open("/sys/class/backlight/intel_backlight/brightness").read().strip())
        mx = int(open("/sys/class/backlight/intel_backlight/max_brightness").read().strip())
        return int(round(cur * 100.0 / max(1, mx)))
    except Exception:
        return 50
def _tb_dbg(msg):
    try:
        ts = time.strftime("%H:%M:%S")
        with open("/dev/shm/tb_logs/events.log", "a", encoding="utf-8") as _f:
            try: os.chmod("/dev/shm/tb_logs/events.log", 0o666)
            except Exception: pass
            _f.write(f"[{ts}] {msg}\n")
        if os.path.getsize("/dev/shm/tb_logs/events.log") > 32768:
            lines = open("/dev/shm/tb_logs/events.log", encoding="utf-8").readlines()[-80:]
            open("/dev/shm/tb_logs/events.log", "w", encoding="utf-8").writelines(lines)
    except Exception:
        pass
def start_touch_listener(sudo_user, sudo_uid):
    import threading
    def worker():
        try:
            import evdev
            from evdev import ecodes
            dev = None
            for path in sorted(evdev.list_devices()):
                try:
                    d = evdev.InputDevice(path)
                    if "ibridge touchpad" in d.name.lower() and ecodes.EV_ABS in d.capabilities():
                        dev = d
                        break
                except Exception:
                    continue
            if not dev:
                return
            abs_x = dev.absinfo(ecodes.ABS_X)
            a_min, a_max = abs_x.min, abs_x.max
            span = max(1, a_max - a_min)
            def _exec_and_log(cmd_list, label=""):
                def _worker_cmd():
                    c_str = " ".join(str(x) for x in cmd_list)
                    _tb_dbg(f"EXEC: {label or c_str}")
                    try:
                        p = subprocess.run(cmd_list, capture_output=True, text=True, timeout=4)
                        out = (p.stdout or "").strip().replace("\n", " | ")
                        err = (p.stderr or "").strip().replace("\n", " | ")
                        if out:
                            _tb_dbg(f"  stdout: {out[:160]}")
                        if err:
                            _tb_dbg(f"  stderr (rc={p.returncode}): {err[:160]}")
                        elif not out:
                            _tb_dbg(f"  done (exit_code={p.returncode})")
                    except Exception as _ex:
                        _tb_dbg(f"  exec_err: {_ex}")
                threading.Thread(target=_worker_cmd, daemon=True).start()
            def run_user_cmd(args):
                cmd = ["sudo", "-u", ACTIVE_USER, "env", f"XDG_RUNTIME_DIR=/run/user/{ACTIVE_UID}", f"DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/{ACTIVE_UID}/bus"] + args
                _exec_and_log(cmd, " ".join(str(x) for x in args))
            touching = False
            synced_touch = False
            start_pos = None
            last_pos = None
            cur_pos = None
            in_btn_zone = False
            vol_acc = 0.0
            bri_acc = 0.0
            active_slots = set()
            cur_slot = 0
            _uinput_dev = None
            def _send_uinput_key(kcode):
                nonlocal _uinput_dev
                try:
                    if _uinput_dev is None:
                        _uinput_dev = evdev.UInput({ecodes.EV_KEY: [ecodes.KEY_ESC] + [getattr(ecodes, f"KEY_F{i}") for i in range(1, 13)]}, name="tb-virtual-kbd")
                    _uinput_dev.write(ecodes.EV_KEY, kcode, 1)
                    _uinput_dev.syn()
                    time.sleep(0.02)
                    _uinput_dev.write(ecodes.EV_KEY, kcode, 0)
                    _uinput_dev.syn()
                    _tb_dbg(f"UINPUT: /dev/uinput -> EV_KEY code={kcode} (press+release, SYN_REPORT)")
                except Exception:
                    pass
            def finish_touch():
                nonlocal touching, synced_touch, start_pos, last_pos, in_btn_zone, vol_acc
                if touching and synced_touch and start_pos is not None:
                    _c_now = load_cfg()
                    if _c_now.get("mode") == "touchbar_classic":
                        norm_tb = (start_pos - a_min) / span
                        for b in get_tb_classic_buttons(_c_now):
                            if b["x0"] <= norm_tb <= b["x1"]:
                                bid = b["id"]
                                try:
                                    open("/dev/shm/tb_btn_flash.json", "w").write(json.dumps({"id": bid, "t": time.time()}))
                                except Exception:
                                    pass
                                if bid == "esc":
                                    _send_uinput_key(ecodes.KEY_ESC)
                                elif bid.startswith("f") and bid[1:].isdigit():
                                    _send_uinput_key(getattr(ecodes, f"KEY_F{int(bid[1:])}"))
                                elif bid == "toggle_fn":
                                    _c_now["tb_fn_layer"] = not bool(_c_now.get("tb_fn_layer", False))
                                    open(CFG_PATH, "w", encoding="utf-8").write(json.dumps(_c_now, indent=2))
                                elif bid == "bri_dn":
                                    _exec_and_log(["brightnessctl", "-d", "intel_backlight", "set", "8%-"]); _set_tb_osd("bright", max(0, _read_bright_pct() - 8))
                                elif bid == "bri_up":
                                    _exec_and_log(["brightnessctl", "-d", "intel_backlight", "set", "8%+"]); _set_tb_osd("bright", min(100, _read_bright_pct() + 8))
                                elif bid == "kbd_dn":
                                    _exec_and_log(["brightnessctl", "-d", "spi::kbd_backlight", "set", "15%-"])
                                elif bid == "kbd_up":
                                    _exec_and_log(["brightnessctl", "-d", "spi::kbd_backlight", "set", "15%+"])
                                elif bid == "prev":
                                    _tb_dbg("TOUCHBAR: медиа [⏮ Предыдущий трек]"); run_user_cmd(["playerctl", "previous"])
                                elif bid == "play":
                                    _tb_dbg("TOUCHBAR: медиа [⏯ Пауза / Пуск]"); run_user_cmd(["playerctl", "play-pause"])
                                elif bid == "next":
                                    _tb_dbg("TOUCHBAR: медиа [⏭ Следующий трек]"); run_user_cmd(["playerctl", "next"])
                                elif bid == "mute":
                                    run_user_cmd(["sh", "-c", "wpctl set-mute @DEFAULT_AUDIO_SINK@ toggle && wpctl get-volume @DEFAULT_AUDIO_SINK@"])
                                elif bid == "vol_dn":
                                    run_user_cmd(["sh", "-c", "wpctl set-volume @DEFAULT_AUDIO_SINK@ 6%- && wpctl get-volume @DEFAULT_AUDIO_SINK@"])
                                elif bid == "vol_up":
                                    run_user_cmd(["sh", "-c", "wpctl set-volume -l 1.0 @DEFAULT_AUDIO_SINK@ 6%+ && wpctl get-volume @DEFAULT_AUDIO_SINK@"])
                                break
                        touching = False
                        synced_touch = False
                        start_pos = None
                        last_pos = None
                        in_btn_zone = False
                        vol_acc = 0.0
                        bri_acc = 0.0
                        return
                if touching and synced_touch and start_pos is not None and in_btn_zone and not globals().get("_tb_btns_hidden_now", False):
                    norm = (start_pos - a_min) / span
                    rel = (norm - 0.855) / 0.145
                    if rel < 0.33:
                        _tb_dbg("TOUCHBAR: медиа [⏮ Предыдущий трек]"); run_user_cmd(["playerctl", "previous"])
                    elif rel < 0.67:
                        _tb_dbg("TOUCHBAR: медиа [⏯ Пауза / Пуск]"); run_user_cmd(["playerctl", "play-pause"])
                    else:
                        _tb_dbg("TOUCHBAR: медиа [⏭ Следующий трек]"); run_user_cmd(["playerctl", "next"])
                touching = False
                synced_touch = False
                start_pos = None
                last_pos = None
                in_btn_zone = False
                vol_acc = 0.0
                bri_acc = 0.0
            for event in dev.read_loop():
                if event.type == ecodes.EV_ABS:
                    if event.code == ecodes.ABS_MT_SLOT:
                        cur_slot = event.value
                    elif event.code == ecodes.ABS_MT_TRACKING_ID:
                        if event.value >= 0:
                            active_slots.add(cur_slot)
                            touching = True
                            synced_touch = False
                            start_pos = None
                            last_pos = None
                            vol_acc = 0.0
                            bri_acc = 0.0
                        else:
                            active_slots.discard(cur_slot)
                            if not active_slots:
                                finish_touch()
                    elif event.code in (ecodes.ABS_X, ecodes.ABS_MT_POSITION_X):
                        cur_pos = event.value
                        if touching and not synced_touch:
                            start_pos = cur_pos
                            last_pos = cur_pos
                elif event.type == ecodes.EV_KEY and event.code == ecodes.BTN_TOUCH:
                    if event.value == 1 and not touching:
                        touching = True
                        synced_touch = False
                        start_pos = None
                        last_pos = None
                        vol_acc = 0.0
                        bri_acc = 0.0
                    elif event.value == 0:
                        finish_touch()
                elif event.type == ecodes.EV_SYN and event.code == ecodes.SYN_REPORT:
                    if touching and cur_pos is not None:
                        if not synced_touch:
                            synced_touch = True
                            start_pos = cur_pos
                            last_pos = cur_pos
                            norm = (start_pos - a_min) / span
                            cfg = load_cfg()
                            if globals().get("_tb_btns_hidden_now", False) and norm >= 0.855 and cfg.get("mode") != "touchbar_classic":
                                globals()["_tb_btn_wake_ts"] = time.monotonic()
                                _tb_dbg("TOUCHBAR: тап по скрытой зоне медиа-кнопок -> плавное появление")
                                try:
                                    if os.path.exists("/dev/shm/tb_logs/debug_override.json"):
                                        _ov_w = json.loads(open("/dev/shm/tb_logs/debug_override.json").read())
                                        if _ov_w.get("force_btns") == "hide":
                                            _ov_w["force_btns"] = ""
                                            open("/dev/shm/tb_logs/debug_override.json", "w").write(json.dumps(_ov_w))
                                except Exception:
                                    pass
                                in_btn_zone = True
                            else:
                                in_btn_zone = bool(cfg.get("show_buttons", True)) and (norm >= 0.855)
                        elif not in_btn_zone and last_pos is not None:
                            delta = cur_pos - last_pos
                            last_pos = cur_pos
                            if abs(delta) > span * 0.002:
                                _c_sw = load_cfg()
                                if len(active_slots) >= 2 and bool(_c_sw.get("two_finger_bright", True)):
                                    bri_acc += delta / span
                                    b_step = int(bri_acc * 110.0 * float(_c_sw.get("bright_sens", 1.0)))
                                    if abs(b_step) >= 2:
                                        sign = "+" if b_step > 0 else "-"
                                        subprocess.run(["brightnessctl", "-d", "intel_backlight", "set", f"{abs(b_step)}%{sign}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                                        _bp = _read_bright_pct()
                                        _set_tb_osd("bright", _bp)
                                        _tb_dbg(f"SWIPE 2-FINGER: яркость экрана -> {_bp}%")
                                        bri_acc -= b_step / (110.0 * max(0.1, float(_c_sw.get("bright_sens", 1.0))))
                                else:
                                    vol_acc += delta / span
                                    step_pct = int(vol_acc * 115)
                                    if abs(step_pct) >= 2:
                                        sign = "+" if step_pct > 0 else "-"
                                        def _vol_upd(_sp=step_pct, _sg=sign):
                                            cmd = ["sudo", "-u", ACTIVE_USER, "env", f"XDG_RUNTIME_DIR=/run/user/{ACTIVE_UID}", f"DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/{ACTIVE_UID}/bus", "sh", "-c", f"wpctl set-volume -l 1.0 @DEFAULT_AUDIO_SINK@ {abs(_sp)}%{_sg} && wpctl get-volume @DEFAULT_AUDIO_SINK@"]
                                            p = subprocess.run(cmd, capture_output=True, text=True)
                                            for tok in p.stdout.split():
                                                try:
                                                    _vp = int(round(float(tok) * 100))
                                                    _set_tb_osd("volume", _vp)
                                                    _tb_dbg(f"SWIPE 1-FINGER: громкость -> {_vp}%")
                                                    break
                                                except Exception:
                                                    pass
                                        threading.Thread(target=_vol_upd, daemon=True).start()
                                        vol_acc -= step_pct / 115.0
        except Exception as e:
            open("/dev/shm/tb_touch.log", "w").write(f"ERR: {e}\n")
    threading.Thread(target=worker, daemon=True).start()
def run_visualizer():
    start_touch_listener("qwlff", "1000")
    if os.path.exists(ERR_PATH):
        os.remove(ERR_PATH)
    sudo_user = ACTIVE_USER
    sudo_uid = ACTIVE_UID
    subprocess.run(["systemctl", "stop", "tiny-dfr.service"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    time.sleep(0.15)
    fd = os.open(find_appletbdrm(), os.O_RDWR | os.O_CLOEXEC)
    class CreateDumb(ctypes.Structure):
        _fields_ = [("height", ctypes.c_uint32), ("width", ctypes.c_uint32), ("bpp", ctypes.c_uint32), ("flags", ctypes.c_uint32), ("handle", ctypes.c_uint32), ("pitch", ctypes.c_uint32), ("size", ctypes.c_uint64)]
    class MapDumb(ctypes.Structure):
        _fields_ = [("handle", ctypes.c_uint32), ("pad", ctypes.c_uint32), ("offset", ctypes.c_uint64)]
    class AddFb(ctypes.Structure):
        _fields_ = [("fb_id", ctypes.c_uint32), ("width", ctypes.c_uint32), ("height", ctypes.c_uint32), ("pitch", ctypes.c_uint32), ("bpp", ctypes.c_uint32), ("depth", ctypes.c_uint32), ("handle", ctypes.c_uint32)]
    class DirtyClip(ctypes.Structure):
        _fields_ = [("x1", ctypes.c_uint16), ("y1", ctypes.c_uint16), ("x2", ctypes.c_uint16), ("y2", ctypes.c_uint16)]
    class DirtyFb(ctypes.Structure):
        _fields_ = [("fb_id", ctypes.c_uint32), ("flags", ctypes.c_uint32), ("color", ctypes.c_uint32), ("num_clips", ctypes.c_uint32), ("clips_ptr", ctypes.c_uint64)]
    class ModeRes(ctypes.Structure):
        _fields_ = [("fb_id_ptr", ctypes.c_uint64), ("crtc_id_ptr", ctypes.c_uint64), ("connector_id_ptr", ctypes.c_uint64), ("encoder_id_ptr", ctypes.c_uint64), ("count_fbs", ctypes.c_uint32), ("count_crtcs", ctypes.c_uint32), ("count_connectors", ctypes.c_uint32), ("count_encoders", ctypes.c_uint32), ("min_width", ctypes.c_uint32), ("max_width", ctypes.c_uint32), ("min_height", ctypes.c_uint32), ("max_height", ctypes.c_uint32)]
    class SetCrtc(ctypes.Structure):
        _fields_ = [("set_connectors_ptr", ctypes.c_uint64), ("count_connectors", ctypes.c_uint32), ("crtc_id", ctypes.c_uint32), ("fb_id", ctypes.c_uint32), ("x", ctypes.c_uint32), ("y", ctypes.c_uint32), ("gamma_size", ctypes.c_uint32), ("mode_valid", ctypes.c_uint32), ("mode", ctypes.c_byte * 68)]
    class GetConn(ctypes.Structure):
        _fields_ = [("encoders_ptr", ctypes.c_uint64), ("modes_ptr", ctypes.c_uint64), ("props_ptr", ctypes.c_uint64), ("prop_values_ptr", ctypes.c_uint64), ("count_modes", ctypes.c_uint32), ("count_props", ctypes.c_uint32), ("count_encoders", ctypes.c_uint32), ("encoder_id", ctypes.c_uint32), ("connector_id", ctypes.c_uint32), ("connector_type", ctypes.c_uint32), ("connector_type_id", ctypes.c_uint32), ("connection", ctypes.c_uint32), ("mm_width", ctypes.c_uint32), ("mm_height", ctypes.c_uint32), ("subpixel", ctypes.c_uint32), ("pad", ctypes.c_uint32)]
    try: fcntl.ioctl(fd, 0x641E, 0)
    except Exception: pass
    def do_ioctl(req, st):
        buf = bytearray(st)
        fcntl.ioctl(fd, req, buf, True)
        ctypes.memmove(ctypes.addressof(st), (ctypes.c_char * len(buf)).from_buffer(buf), len(buf))
    res = ModeRes()
    do_ioctl(0xC04064A0, res)
    fbs = (ctypes.c_uint32 * max(1, res.count_fbs))()
    crtcs = (ctypes.c_uint32 * max(1, res.count_crtcs))()
    conns = (ctypes.c_uint32 * max(1, res.count_connectors))()
    encs = (ctypes.c_uint32 * max(1, res.count_encoders))()
    res.fb_id_ptr = ctypes.addressof(fbs) if res.count_fbs else 0
    res.crtc_id_ptr = ctypes.addressof(crtcs) if res.count_crtcs else 0
    res.connector_id_ptr = ctypes.addressof(conns) if res.count_connectors else 0
    res.encoder_id_ptr = ctypes.addressof(encs) if res.count_encoders else 0
    do_ioctl(0xC04064A0, res)
    conn = GetConn(connector_id=conns[0])
    do_ioctl(0xC05064A7, conn)
    modes = (ctypes.c_byte * (68 * max(1, conn.count_modes)))()
    p_props = (ctypes.c_uint32 * max(1, conn.count_props))()
    p_pvals = (ctypes.c_uint64 * max(1, conn.count_props))()
    p_encs = (ctypes.c_uint32 * max(1, conn.count_encoders))()
    conn.modes_ptr = ctypes.addressof(modes) if conn.count_modes else 0
    conn.props_ptr = ctypes.addressof(p_props) if conn.count_props else 0
    conn.prop_values_ptr = ctypes.addressof(p_pvals) if conn.count_props else 0
    conn.encoders_ptr = ctypes.addressof(p_encs) if conn.count_encoders else 0
    do_ioctl(0xC05064A7, conn)
    dumb = CreateDumb(height=H, width=W, bpp=32)
    do_ioctl(0xC02064B2, dumb)
    class AddFb2(ctypes.Structure):
        _fields_ = [("fb_id", ctypes.c_uint32), ("width", ctypes.c_uint32), ("height", ctypes.c_uint32),
                    ("pixel_format", ctypes.c_uint32), ("flags", ctypes.c_uint32),
                    ("handles", ctypes.c_uint32 * 4), ("pitches", ctypes.c_uint32 * 4),
                    ("offsets", ctypes.c_uint32 * 4), ("modifier", ctypes.c_uint64 * 4)]
    afb = AddFb2(width=W, height=H, pixel_format=0x34325258)                   
    afb.handles[0] = dumb.handle
    afb.pitches[0] = dumb.pitch
    do_ioctl(0xC06864B8, afb)
    mdumb = MapDumb(handle=dumb.handle)
    do_ioctl(0xC01064B3, mdumb)
    import mmap
    mm = mmap.mmap(fd, dumb.size, mmap.MAP_SHARED, mmap.PROT_READ | mmap.PROT_WRITE, offset=mdumb.offset)
    stride_px = max(W, dumb.pitch // 4)
    fb = np.frombuffer(mm, dtype=np.uint32)[:H * stride_px].reshape((H, stride_px))[:, :W]
    c_arr = (ctypes.c_uint32 * 1)(conns[0])
    crtc_ok = False
    for c_id in crtcs:
        sc = SetCrtc(set_connectors_ptr=ctypes.addressof(c_arr), count_connectors=1, crtc_id=c_id, fb_id=afb.fb_id, mode_valid=1)
        ctypes.memmove(sc.mode, modes, 68)
        try:
            do_ioctl(0xC06864A2, sc)
            crtc_ok = True
            break
        except OSError:
            continue
    if not crtc_ok:
        raise RuntimeError(f"SetCrtc failed: modes={conn.count_modes}, crtcs={list(crtcs)}")
    clip = DirtyClip(0, 0, W, H)
    dirty = DirtyFb(fb_id=afb.fb_id, num_clips=1, clips_ptr=ctypes.addressof(clip))
    cfg = load_cfg()
    last_gain = cfg.get("gain", 1.2)
    write_cava_conf(last_gain)
    cmd = ["sudo", "-u", sudo_user, "env", f"XDG_RUNTIME_DIR=/run/user/{sudo_uid}", "stdbuf", "-o0", "cava", "-p", "/run/tb_cava.conf"] if sudo_user else ["stdbuf", "-o0", "cava", "-p", "/run/tb_cava.conf"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    def cleanup(*_):
        proc.terminate()
        fb.fill(0)
        draw_media_buttons.cur_mode = mode_name
        try: fcntl.ioctl(fd, 0xC01864B1, bytearray(dirty))
        except Exception: pass
        os.close(fd)
        if os.path.exists("/usr/lib/systemd/system/tiny-dfr.service"):
            subprocess.run(["systemctl", "start", "tiny-dfr.service"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
        sys.exit(0)
    signal.signal(signal.SIGINT, cleanup)
    signal.signal(signal.SIGTERM, cleanup)
    peaks = np.zeros(BARS, dtype=np.float32)
    matrix_drops = np.random.uniform(0, W, size=90).astype(np.float32)
    matrix_speeds = np.random.uniform(0.8, 2.4, size=90).astype(np.float32)
    x_row = np.arange(W)[None, :]
    last_cfg_check, noctalia_hex = 0.0, "#00e5ff"
    while True:
        _p_fd = proc.stdout.fileno()
        try:
            os.set_blocking(_p_fd, False)
        except Exception:
            pass
        _rdy, _, _ = _sel_tb.select([_p_fd], [], [], 3.5)
        if not _rdy:
            try: proc.kill()
            except Exception: pass
            os._exit(0)
        _chunks = []
        while True:
            try:
                _c = os.read(_p_fd, 65536)
                if not _c:
                    break
                _chunks.append(_c)
            except BlockingIOError:
                break
        _buf_all = b"".join(_chunks)
        if len(_buf_all) < BARS:
            time.sleep(0.005)
            continue
        raw_bytes = _buf_all[-BARS:]
        now_m = time.monotonic()
        if now_m - last_cfg_check > 0.25:
            last_cfg_check = now_m
            cfg = load_cfg()
            if abs(cfg.get("gain", 1.2) - last_gain) > 0.05:
                last_gain = cfg.get("gain", 1.2)
                write_cava_conf(last_gain)
                proc.send_signal(signal.SIGUSR1)
            if cfg.get("use_noctalia", True):
                noctalia_hex = get_noctalia_color(cfg.get("color", "#00e5ff"))
        _cur_wall = time.time()
        _prev_wall = globals().get("_last_wall_t", _cur_wall)
        globals()["_last_wall_t"] = _cur_wall
        if abs(_cur_wall - _prev_wall) > 4.0:
            try: proc.kill()
            except Exception: pass
            time.sleep(5.5)
            os._exit(0)
        vals = np.frombuffer(raw_bytes, dtype=np.uint8).astype(np.float32)
        _now_snd = time.monotonic()
        if float(np.max(vals)) > 3.0:
            globals()["_last_sound_t"] = _now_snd
        _idle_sec = _now_snd - globals().get("_last_sound_t", _now_snd)
        _dbg_ov = {}
        try:
            if os.path.exists("/dev/shm/tb_logs/debug_override.json"):
                _dbg_ov = json.loads(open("/dev/shm/tb_logs/debug_override.json").read())
        except Exception:
            pass
        if "burn_in_sec" in _dbg_ov:
            cfg["burn_in_interval"] = float(_dbg_ov["burn_in_sec"])
        _idle_act = cfg.get("idle_mode", "sysmon")
        mode_name = cfg.get("mode", "fl_studio")
        _idle_delay = float(cfg.get("idle_delay", 12.0))
        _is_idle = (_idle_sec > _idle_delay) and (_idle_act != "off") and (mode_name not in ("oel_sysmon", "idle_weather"))
        if _is_idle and _idle_act == "sysmon":
            mode_name = "oel_sysmon"
        _force_sc = _dbg_ov.get("force_scene", "")
        if _force_sc == "sysmon":
            mode_name = "oel_sysmon"
        elif _force_sc == "robot":
            mode_name = "oel_studio"
            cfg["oel_scene"] = 24
            cfg["oel_anim"] = 24
        _want_btns = bool(cfg.get("show_buttons", True)) and (mode_name != "touchbar_classic")
        _auto_hide_b = bool(cfg.get("auto_hide_buttons", False))
        _btn_wake_t = globals().get("_tb_btn_wake_ts", 0.0)
        _f_btns = _dbg_ov.get("force_btns", "")
        if _f_btns == "hide":
            _target_slide = 0.0
        elif _f_btns == "show":
            _target_slide = 1.0
        elif not _want_btns:
            _target_slide = 0.0
        elif _auto_hide_b and (_idle_sec > float(cfg.get("btn_hide_delay", 4.0))) and (time.monotonic() - _btn_wake_t > float(cfg.get("btn_hide_delay", 4.0))):
            _target_slide = 0.0
        else:
            _target_slide = 1.0
        _cur_slide = globals().get("_tb_btn_slide", 1.0 if _want_btns else 0.0)
        _cur_slide += (_target_slide - _cur_slide) * 0.24
        if abs(_target_slide - _cur_slide) < 0.02:
            _cur_slide = _target_slide
        globals()["_tb_btn_slide"] = _cur_slide
        globals()["_tb_btns_hidden_now"] = (_cur_slide < 0.92)
        show_btns = (_cur_slide > 0.03)
        vis_H = int(H - 300 * _cur_slide)
        base_hex = noctalia_hex if cfg.get("use_noctalia", True) else cfg.get("color", "#00e5ff")
        r0, g0, b0 = hex_to_rgb(base_hex)
        h_hsv, s_hsv, v_hsv = colorsys.rgb_to_hsv(r0 / 255.0, g0 / 255.0, b0 / 255.0)
        r_m, g_m, b_m = [int(c * 255) for c in colorsys.hsv_to_rgb(h_hsv, float(cfg.get("saturation", 0.55)), v_hsv)]
        main_col = rgb_to_u32(r_m, g_m, b_m)
        lr, lg, lb = hex_to_rgb(cfg.get("line_color", "#ffffff"))
        line_col = rgb_to_u32(lr, lg, lb)
        if cfg.get("custom_fill", False):
            fill_col = rgb_to_u32(*hex_to_rgb(cfg.get("fill_color", "#006688")))
        else:
            dim = float(cfg.get("bottom_dim", 1.0))
            fill_col = rgb_to_u32(r_m * 0.45 * dim, g_m * 0.45 * dim, b_m * 0.45 * dim)
        fb.fill(0)
        thick = int(cfg.get("line_thickness", 2))
        smooth_k = max(1, int(cfg.get("wave_smooth", 2)))
        peak_fall = float(cfg.get("peak_fall", 1.2))
        gap = max(1, int(cfg.get("bar_gap", 5)))
        ref_size = float(cfg.get("reflect_size", 0.4))
        ref_dim = float(cfg.get("reflect_dim", 0.35))
        if mode_name == "smooth_wave":
            ctrl = np.concatenate([[vals[0] * 0.2], vals, [vals[-1] * 0.2]])
            curve = np.interp(np.arange(vis_H), np.linspace(0, vis_H - 1, len(ctrl)), (ctrl / 255.0) * (W - 10) + 4.0)
            if smooth_k > 1:
                ker = np.ones(smooth_k * 4 + 1) / (smooth_k * 4 + 1)
                curve = np.convolve(curve, ker, mode="same")
            h_col = np.clip(curve, 4, W - 4).astype(np.int32)[:, None]
            reg = fb[:vis_H, :]
            reg[(x_row >= 3) & (x_row < h_col - thick)] = fill_col
            reg[(x_row >= h_col - thick) & (x_row <= h_col)] = line_col
        elif mode_name == "neon_pulse":
            ctrl = np.concatenate([[0.0], vals, [0.0]])
            mid = max(6, int(6 + ref_size * 22))
            amp = np.interp(np.arange(vis_H), np.linspace(0, vis_H - 1, len(ctrl)), (ctrl / 255.0) * (W - mid - 4))
            ker = np.ones(smooth_k * 3 + 1) / (smooth_k * 3 + 1)
            amp = np.convolve(amp, ker, mode="same")
            top_c = np.clip(mid + amp, mid, W - 4).astype(np.int32)[:, None]
            bot_c = np.clip(mid - amp * ref_size, 3, mid).astype(np.int32)[:, None]
            reg = fb[:vis_H, :]
            reg[(x_row >= mid) & (x_row < top_c - thick)] = fill_col
            if ref_size > 0.02:
                bot_c = np.clip(mid - 2 - amp * ref_size, 3, mid - 2).astype(np.int32)[:, None]
                reg[(x_row >= bot_c) & (x_row <= mid - 2)] = rgb_to_u32(r_m * ref_dim, g_m * ref_dim, b_m * ref_dim)
                reg[(x_row >= bot_c) & (x_row <= bot_c + max(1, thick - 1))] = rgb_to_u32(lr * ref_dim, lg * ref_dim, lb * ref_dim)
            reg[(x_row >= top_c - thick) & (x_row <= top_c)] = line_col
        elif mode_name == "center_wave":
            ctrl = np.concatenate([[0.0], vals, [0.0]])
            mid = W // 2
            amp = np.interp(np.arange(vis_H), np.linspace(0, vis_H - 1, len(ctrl)), (ctrl / 255.0) * (mid - 5))
            ker = np.ones(smooth_k * 3 + 1) / (smooth_k * 3 + 1)
            amp = np.convolve(amp, ker, mode="same")
            top_c = (mid + amp).astype(np.int32)[:, None]
            bot_c = (mid - amp * max(0.05, ref_size * 1.4)).astype(np.int32)[:, None]
            reg = fb[:vis_H, :]
            reg[(x_row >= mid) & (x_row <= top_c)] = fill_col
            if ref_size > 0.02:
                reg[(x_row >= bot_c) & (x_row < mid)] = rgb_to_u32(r_m * ref_dim, g_m * ref_dim, b_m * ref_dim)
            reg[(x_row >= top_c - thick) & (x_row <= top_c)] = line_col
            if ref_size > 0.02:
                reg[(x_row >= bot_c) & (x_row <= bot_c + thick)] = rgb_to_u32(lr * max(0.3, ref_dim * 1.4), lg * max(0.3, ref_dim * 1.4), lb * max(0.3, ref_dim * 1.4))
        elif mode_name == "fl_studio":
            timer_w = int(cfg.get("fl_timer_w", 262))
            meter_w = int(cfg.get("fl_meter_w", 365))
            t_start = 4
            w_start = t_start + timer_w + 5
            wave_w = max(120, vis_H - timer_w - meter_w - 18)
            m_start = w_start + wave_w + 5
            if not hasattr(draw_media_buttons, "fl_lut_bright") or len(draw_media_buttons.fl_lut_bright) != max(10, meter_w - 6):
                m_len = max(10, meter_w - 6)
                bright, dim_l = np.zeros(m_len, dtype=np.uint32), np.zeros(m_len, dtype=np.uint32)
                for j in range(m_len):
                    t = j / max(1, m_len - 1)
                    if t < 0.52:
                        k = t / 0.52
                        r, g, b = int(175 + 45 * k), int(195 + 30 * k), int(190 - 20 * k)
                    elif t < 0.80:
                        k = (t - 0.52) / 0.28
                        r, g, b = int(220 + 30 * k), int(225 - 45 * k), int(170 - 115 * k)
                    else:
                        k = (t - 0.80) / 0.20
                        r, g, b = int(250 - 10 * k), int(180 - 105 * k), int(55 - 15 * k)
                    bright[j] = (r << 16) | (g << 8) | b
                    dim_l[j] = ((r // 4) << 16) | ((g // 4) << 8) | (b // 4)
                draw_media_buttons.fl_lut_bright, draw_media_buttons.fl_lut_dim = bright, dim_l
                draw_media_buttons.fl_peaks = [0.0, 0.0]
                draw_media_buttons.fl_t0 = time.monotonic()
                draw_media_buttons.fl_phase = 0.0
                draw_media_buttons.fl_last_poll = 0.0
                draw_media_buttons.fl_mpris_pos = None
                draw_media_buttons.fl_mpris_playing = False
                draw_media_buttons.fl_silence_since = None
                draw_media_buttons.seg_map = {"0": (1,1,1,1,1,1,0), "1": (0,1,1,0,0,0,0), "2": (1,1,0,1,1,0,1), "3": (1,1,1,1,0,0,1), "4": (0,1,1,0,0,1,1), "5": (1,0,1,1,0,1,1), "6": (1,0,1,1,1,1,1), "7": (1,1,1,0,0,0,0), "8": (1,1,1,1,1,1,1), "9": (1,1,1,1,0,1,1)}
            bright_lut, dim_lut = draw_media_buttons.fl_lut_bright, draw_media_buttons.fl_lut_dim
            def draw_box(y0, bw):
                y1 = min(H, y0 + bw)
                if y1 - y0 >= 6:
                    fb[y0:y1, 4:W - 4] = 0x1A1F23
                    fb[y0:y1, 3] = fb[y0:y1, W - 4] = fb[y0, 3:W - 3] = fb[y1 - 1, 3:W - 3] = 0x4A5158
            draw_box(t_start, timer_w)
            dt = now_m - draw_media_buttons.fl_t0
            draw_media_buttons.fl_t0 = now_m
            if cfg.get("fl_timer_mode", "track") == "clock":
                lt = time.localtime()
                t_str = f"{lt.tm_hour % 10}:{lt.tm_min:02d}:{lt.tm_sec:02d}"
            else:
                if now_m - draw_media_buttons.fl_last_poll > 0.35:
                    draw_media_buttons.fl_last_poll = now_m
                    try:
                        out = "" 
                        if "|" in out:
                            st, pos_us = out.split("|", 1)
                            draw_media_buttons.fl_mpris_playing = (st == "Playing")
                            draw_media_buttons.fl_mpris_pos = int(pos_us) / 1_000_000.0
                            draw_media_buttons.fl_elapsed = draw_media_buttons.fl_mpris_pos
                    except Exception:
                        draw_media_buttons.fl_mpris_pos = None
                if draw_media_buttons.fl_mpris_pos is not None:
                    if draw_media_buttons.fl_mpris_playing:
                        draw_media_buttons.fl_elapsed = getattr(draw_media_buttons, "fl_elapsed", 0.0) + dt
                else:
                    if float(np.max(vals)) > 6.0:
                        if draw_media_buttons.fl_silence_since and (now_m - draw_media_buttons.fl_silence_since) > 2.5:
                            draw_media_buttons.fl_elapsed = 0.0
                        draw_media_buttons.fl_silence_since = None
                        draw_media_buttons.fl_elapsed = getattr(draw_media_buttons, "fl_elapsed", 0.0) + dt
                    elif draw_media_buttons.fl_silence_since is None:
                        draw_media_buttons.fl_silence_since = now_m
                elapsed = getattr(draw_media_buttons, "fl_elapsed", 0.0)
                t_str = f"{int(elapsed // 60) % 10}:{int(elapsed) % 60:02d}:{int((elapsed * 100) % 100):02d}"
            cur_y = t_start + 14
            for idx_ch, ch in enumerate(t_str):
                if cur_y + 28 >= t_start + timer_w: break
                if ch == ":":
                    fb[cur_y + 1:cur_y + 5, 33:37] = fb[cur_y + 1:cur_y + 5, 20:24] = 0xD2D8DE
                    cur_y += 11
                    continue
                is_small = idx_ch >= 5
                dw, dh, xb, th = (20 if is_small else 27), (28 if is_small else 36), 12, 3
                xt = xb + dh
                xm = (xb + xt) // 2
                seg_rects = [(cur_y+2,cur_y+dw-2,xt-th,xt),(cur_y+dw-th,cur_y+dw,xm+1,xt-2),(cur_y+dw-th,cur_y+dw,xb+2,xm-1),(cur_y+2,cur_y+dw-2,xb,xb+th),(cur_y,cur_y+th,xb+2,xm-1),(cur_y,cur_y+th,xm+1,xt-2),(cur_y+2,cur_y+dw-2,xm-1,xm+2)]
                for s_on, (sy0, sy1, sx0, sx1) in zip(draw_media_buttons.seg_map[ch], seg_rects):
                    fb[sy0:sy1, sx0:sx1] = 0xDCE1E6 if s_on else 0x262D33
                cur_y += dw + (7 if is_small else 9)
            draw_box(w_start, wave_w)
            inner_w = max(10, wave_w - 6)
            energy, sharpness = float(np.mean(vals)) / 255.0, float(cfg.get("fl_sharpness", 1.0))
            if energy > 0.015: draw_media_buttons.fl_phase += 0.22 + energy * 0.18
            n_nodes = max(40, inner_w // max(5, int(14 - sharpness * 7)))
            node_x = np.linspace(0, inner_w - 1, n_nodes)
            spec_env = np.interp(node_x, np.linspace(0, inner_w - 1, len(vals)), vals / 255.0)
            alt = np.where((np.arange(n_nodes) + int(draw_media_buttons.fl_phase)) % 2 == 0, 1.0, -1.0)
            mod = 0.65 + 0.35 * np.sin(node_x * 0.17 + draw_media_buttons.fl_phase * 0.8)
            node_y = 9.0 + spec_env * (W - 22) + alt * mod * sharpness * (1.5 + spec_env * 15.0)
            node_y[0] = node_y[-1] = 9.0
            h_col = np.clip(np.interp(np.arange(inner_w), node_x, node_y), 7.0, W - 7.0).astype(np.int32)[:, None]
            w_reg = fb[w_start + 3:w_start + 3 + inner_w, :]
            w_reg[(x_row >= 5) & (x_row < h_col - 1)] = 0x2A3138
            w_reg[(x_row >= h_col - 1) & (x_row <= h_col)] = 0xF0F3F7
            draw_box(m_start, meter_w)
            m_inner, left_edge = max(4, meter_w - 6), m_start + 3
            fb[left_edge:left_edge + m_inner, 6:14] = 0x121518
            fb[left_edge:left_edge + m_inner:12, 7:12] = 0x5A626A
            lvl_l, lvl_r = min(1.0, float(np.percentile(vals[:BARS // 2], 85)) / 215.0), min(1.0, float(np.percentile(vals[BARS // 4:], 85)) / 210.0)
            for ch_idx, (lvl, x0, x1) in enumerate([(lvl_l, 36, W - 7), (lvl_r, 17, 33)]):
                fb[left_edge:left_edge + m_inner, x0:x1] = dim_lut[:, None]
                fill_len = int(lvl * m_inner)
                draw_media_buttons.fl_peaks[ch_idx] = max(float(fill_len), draw_media_buttons.fl_peaks[ch_idx] - peak_fall)
                pk_len = int(draw_media_buttons.fl_peaks[ch_idx])
                if fill_len > 0: fb[left_edge:left_edge + fill_len, x0:x1] = bright_lut[:fill_len][:, None]
                if pk_len > 2: fb[left_edge + pk_len - 2:min(left_edge + m_inner, left_edge + pk_len + 1), x0:x1] = bright_lut[min(m_inner - 1, pk_len)]
        elif mode_name == "synthwave":
            fb[:vis_H, 4:24:5] = 0x2A103C
            fb[:vis_H:36, 4:24] = 0x3D1658
            if "_sw_lut" not in globals():
                _t_sw = np.linspace(0.0, 1.0, max(1, W - 24))
                globals()["_sw_lut"] = (255 << 16) | ((40 + 180 * (1.0 - _t_sw)).astype(np.uint32) << 8) | (180 * _t_sw + 75).astype(np.uint32)
            _sw_lut = globals()["_sw_lut"]
            step = max(3, vis_H // BARS)
            bw = max(1, step - gap)
            for i, v in enumerate(vals):
                h_px, y0 = int((v / 255.0) * (W - 24)), i * step
                if y0 + bw > vis_H: break
                if h_px > 0: fb[y0:y0 + bw, 24:24 + h_px] = _sw_lut[:h_px]
        elif mode_name == "cyber_matrix":
            spd, energy = float(cfg.get("matrix_speed", 1.0)), float(np.mean(vals)) / 255.0
            _fades = np.linspace(1.0, 0.0, 14, endpoint=False)
            _cm_lut = np.array([0xE8FFF0] + [rgb_to_u32(r_m * f * 0.4, max(g_m, 220) * f, b_m * f * 0.5) for f in _fades[1:]], dtype=np.uint32)
            col_step = max(4, vis_H // len(matrix_drops))
            for idx_c in range(len(matrix_drops)):
                y0 = idx_c * col_step
                if y0 + 3 >= vis_H: break
                matrix_drops[idx_c] -= matrix_speeds[idx_c] * spd * (0.6 + energy * 2.5)
                if matrix_drops[idx_c] < 3: matrix_drops[idx_c] = W - 4
                head = int(matrix_drops[idx_c])
                x_s = max(3, head)
                x_e = min(W - 3, head + 14)
                if x_e > x_s:
                    fb[y0:y0 + 3, x_s:x_e] = _cm_lut[x_s - head:x_e - head]
        elif mode_name == "fire_eq":
            if "_fe_lut" not in globals():
                _tf = np.linspace(0.0, 1.0, max(1, W - 6))
                _rf = np.where(_tf < 0.4, 180 + 75 * (_tf / 0.4), 255).astype(np.uint32)
                _gf = np.where(_tf < 0.4, 20 + 90 * (_tf / 0.4), np.where(_tf < 0.8, 110 + 130 * ((_tf - 0.4) / 0.4), 240)).astype(np.uint32)
                _bf = np.where(_tf < 0.4, 0, np.where(_tf < 0.8, 10, 140 + 115 * ((_tf - 0.8) / 0.2))).astype(np.uint32)
                globals()["_fe_lut"] = (_rf << 16) | (_gf << 8) | _bf
            _fe_lut = globals()["_fe_lut"]
            step = max(3, vis_H // BARS)
            bw = max(1, step - gap)
            for i, v in enumerate(vals):
                h_px, y0 = int((v / 255.0) * (W - 6)), i * step
                if y0 + bw > vis_H: break
                peaks[i] = max(h_px, peaks[i] - peak_fall)
                if h_px > 0: fb[y0:y0 + bw, 3:3 + h_px] = _fe_lut[:h_px]
                if cfg.get("show_peaks", False) and peaks[i] > 3:
                    pk = int(peaks[i])
                    fb[y0:y0 + bw, max(3, pk - 1):min(W - 3, pk + 1)] = 0xFFF8D6
        elif mode_name == "bars":
            step = max(3, vis_H // BARS)
            bw = max(1, step - gap)
            for i, v in enumerate(vals):
                h_px, y0 = int((v / 255.0) * (W - 6)), i * step
                if y0 + bw > vis_H: break
                peaks[i] = max(h_px, peaks[i] - peak_fall)
                if h_px > 0: fb[y0:y0 + bw, 3:3 + h_px] = main_col
                if cfg.get("show_peaks", False) and peaks[i] > 3:
                    pk = int(peaks[i])
                    fb[y0:y0 + bw, max(3, pk - 1):min(W - 3, pk + 1)] = line_col
        elif mode_name == "mirror_bars":
            step = max(3, vis_H // BARS)
            bw, mid = max(1, step - gap), W // 2
            for i, v in enumerate(vals):
                h_px, y0 = int((v / 255.0) * (mid - 4)), i * step
                if y0 + bw > vis_H: break
                peaks[i] = max(h_px, peaks[i] - peak_fall)
                if h_px > 0: fb[y0:y0 + bw, mid - h_px:mid + h_px] = main_col
                if cfg.get("show_peaks", False) and peaks[i] > 3:
                    pk = int(peaks[i])
                    fb[y0:y0 + bw, max(3, mid - pk):max(4, mid - pk + 2)] = line_col
                    fb[y0:y0 + bw, min(W - 5, mid + pk - 2):min(W - 3, mid + pk)] = line_col
        elif mode_name == "touchbar_classic":
            _act_k = globals().get("_tb_classic_active_key", "") if (time.monotonic() - globals().get("_tb_classic_active_ts", 0.0) < 0.18) else ""
            _c_rgb = np.clip(render_touchbar_classic(vis_H, W, cfg, active_key=_act_k) * 255.0, 0, 255).astype(np.uint32)
            fb[:vis_H, :] = (_c_rgb[:, :, 0] << 16) | (_c_rgb[:, :, 1] << 8) | _c_rgb[:, :, 2]
        elif mode_name.startswith("oel_"):
            render_pioneer_oel(fb, vis_H, mode_name, vals, now_m, cfg, r_m, g_m, b_m, W, rgb_to_u32)
        elif mode_name == "segments":
            step = max(3, vis_H // BARS)
            bw = max(1, step - gap)
            segs_n = max(4, int(cfg.get("segments_count", 12)))
            seg_h = max(2, (W - 8) // segs_n)
            for i, v in enumerate(vals):
                active, y0 = int((v / 255.0) * segs_n), i * step
                if y0 + bw > vis_H: break
                for s in range(active):
                    x0, x1 = 4 + s * seg_h, min(W - 4, 4 + (s + 1) * seg_h - 2)
                    if x1 > x0: fb[y0:y0 + bw, x0:x1] = line_col if s >= segs_n - 2 else main_col
        old_disp = float(cfg.get("old_display", 0.45)) if cfg.get("old_display_on", True) else 0.0
        if old_disp > 0.02:
            v_lvl = int(34 * old_disp)
            tint = cfg.get("old_display_tint", "vfd_green")
            t_mul = {"vfd_green": (0.55, 1.15, 0.95), "amber": (1.25, 0.80, 0.30), "lcd_blue": (0.50, 0.85, 1.25), "graphite": (0.95, 0.95, 1.0)}.get(tint, (0.55, 1.15, 0.95))
            ghost_col = rgb_to_u32(v_lvl * t_mul[0], v_lvl * t_mul[1], v_lvl * t_mul[2])
            ghost_dim = rgb_to_u32(v_lvl * 0.55 * t_mul[0], v_lvl * 0.55 * t_mul[1], v_lvl * 0.55 * t_mul[2])
            reg_g = fb[:vis_H, :]
            if mode_name in ("bars", "mirror_bars", "fire_eq", "synthwave"):
                step = max(3, vis_H // BARS)
                bw = max(1, step - gap)
                for i in range(BARS):
                    y0 = i * step
                    if y0 + bw > vis_H: break
                    sub = reg_g[y0:y0 + bw, 3:W - 3]
                    sub[sub == 0] = ghost_col
                for gx in (14, 28, 42, 52):
                    line_s = reg_g[:, gx]
                    line_s[line_s == 0] = ghost_dim
            elif mode_name == "segments":
                step = max(3, vis_H // BARS)
                bw = max(1, step - gap)
                segs_n = max(4, int(cfg.get("segments_count", 12)))
                seg_h = max(2, (W - 8) // segs_n)
                for i in range(BARS):
                    y0 = i * step
                    if y0 + bw > vis_H: break
                    for s in range(segs_n):
                        x0, x1 = 4 + s * seg_h, min(W - 4, 4 + (s + 1) * seg_h - 2)
                        if x1 > x0:
                            cell = reg_g[y0:y0 + bw, x0:x1]
                            cell[cell == 0] = ghost_col
            elif mode_name in ("smooth_wave", "neon_pulse", "center_wave"):
                grid_y = reg_g[::45, 4:W - 4]
                grid_y[grid_y == 0] = ghost_dim
                for gx in (15, 30, 45):
                    grid_x = reg_g[::6, gx]
                    grid_x[grid_x == 0] = ghost_col
            elif mode_name == "cyber_matrix":
                col_step = max(4, vis_H // len(matrix_drops))
                for idx_c in range(len(matrix_drops)):
                    y0 = idx_c * col_step
                    if y0 + 3 < vis_H:
                        col_m = reg_g[y0:y0 + 3, 4:W - 4:4]
                        col_m[col_m == 0] = ghost_dim
            elif mode_name == "fl_studio":
                w_end_g = min(vis_H - 375, 4 + 262 + 5 + max(120, vis_H - 262 - 365 - 18))
                osc_g = fb[274:max(280, w_end_g), 5:W - 5]
                osc_g[::24, :][osc_g[::24, :] == 0x1A1F23] = rgb_to_u32(26 + v_lvl, 31 + v_lvl, 35 + v_lvl)
                osc_g[:, ::12][osc_g[:, ::12] == 0x1A1F23] = rgb_to_u32(26 + v_lvl, 31 + v_lvl, 35 + v_lvl)
        if show_btns:
            draw_media_buttons(fb, vis_H, style_fl=(mode_name == "fl_studio"))
            if mode_name == "oel_hotline" and vis_H < H:               
                zs = vis_H + 4
                zw = H - zs - 4
                if zw >= 60:
                    fb[vis_H:H, :] = rgb_to_u32(28, 4, 34)
                    fb[vis_H:H:3, 2:W-2:3] = rgb_to_u32(55, 10, 62)
                    fb[vis_H:H, 0] = fb[vis_H:H, W - 1] = rgb_to_u32(255, 45, 165)
                    fb[vis_H, :] = rgb_to_u32(20, 240, 230)
                    fb[H - 1, :] = rgb_to_u32(255, 45, 165)
                    sw = (zw - 8) // 3
                    fg_h = rgb_to_u32(40, 250, 240)
                    cb_h = rgb_to_u32(255, 45, 165)
                    ci_h = rgb_to_u32(20, 225, 215)
                    for bi in range(3):
                        by0 = zs + bi * (sw + 4)
                        bw = sw if bi < 2 else (H - 4 - by0)
                        fb[by0:by0 + bw, 4:W - 4] = rgb_to_u32(38, 6, 44)
                        fb[by0:by0 + bw, 3] = fb[by0:by0 + bw, W - 4] = cb_h
                        fb[by0, 3:W - 3] = fb[by0 + bw - 1, 3:W - 3] = cb_h
                        fb[by0 + 2:by0 + bw - 2, 5] = fb[by0 + 2:by0 + bw - 2, W - 6] = ci_h
                        fb[by0 + 2, 5:W - 5] = fb[by0 + bw - 3, 5:W - 5] = ci_h
                        cy, cx = by0 + bw // 2, W // 2
                        if bi == 0:
                            fb[cy - 11:cy - 8, cx - 8:cx + 9] = fg_h
                            for k in range(11): fb[cy - 6 + k, cx - k // 2:cx + k // 2 + 1] = fg_h
                        elif bi == 1:
                            for k in range(11): fb[cy - 10 + k, cx - (10 - k) // 2:cx + (10 - k) // 2 + 1] = fg_h
                            fb[cy + 4:cy + 7, cx - 8:cx + 9] = fg_h
                            fb[cy + 9:cy + 12, cx - 8:cx + 9] = fg_h
                        elif bi == 2:
                            for k in range(11): fb[cy - 10 + k, cx - (10 - k) // 2:cx + (10 - k) // 2 + 1] = fg_h
                            fb[cy + 3:cy + 6, cx - 8:cx + 9] = fg_h
            elif mode_name == "oel_winamp" and vis_H < H:                   
                zs = vis_H + 4
                zw = H - zs - 4
                if zw >= 60:
                    fb[vis_H:H, :] = rgb_to_u32(34, 37, 49)
                    fb[vis_H:H, W - 1] = rgb_to_u32(118, 128, 158)
                    fb[vis_H:H, 0] = rgb_to_u32(14, 16, 22)
                    fb[vis_H, :] = rgb_to_u32(118, 128, 158)
                    bw = (zw - 12) // 3
                    c_face = rgb_to_u32(194, 200, 214)
                    c_hi = rgb_to_u32(238, 242, 250)
                    c_lo = rgb_to_u32(82, 88, 106)
                    c_sym = rgb_to_u32(36, 44, 68)
                    for bi in range(3):
                        y0 = zs + bi * (bw + 6)
                        y1 = min(H - 4, y0 + bw)
                        if y1 - y0 < 16: continue
                        fb[y0:y1, 7:W - 7] = c_face
                        fb[y0:y1, W - 7] = c_hi
                        fb[y0:y1, W - 8] = c_hi
                        fb[y0, 7:W - 7] = c_hi
                        fb[y0 + 1, 7:W - 7] = c_hi
                        fb[y0:y1, 7] = c_lo
                        fb[y0:y1, 8] = c_lo
                        fb[y1 - 1, 7:W - 7] = c_lo
                        fb[y1 - 2, 7:W - 7] = c_lo
                        cy, cx = (y0 + y1) // 2, W // 2
                        if bi == 0:
                            fb[cy - 10:cy - 7, cx - 8:cx + 9] = c_sym
                            for k in range(10): fb[cy + 9 - k, cx - (9 - k) // 2:cx + (9 - k) // 2 + 1] = c_sym
                        elif bi == 1:
                            for k in range(10): fb[cy - 9 + k, cx - (9 - k) // 2:cx + (9 - k) // 2 + 1] = c_sym
                            fb[cy + 4:cy + 7, cx - 8:cx + 9] = c_sym
                            fb[cy + 9:cy + 12, cx - 8:cx + 9] = c_sym
                        elif bi == 2:
                            for k in range(10): fb[cy - 9 + k, cx - (9 - k) // 2:cx + (9 - k) // 2 + 1] = c_sym
                            fb[cy + 4:cy + 7, cx - 8:cx + 9] = c_sym
            elif mode_name == "oel_cassette" and vis_H < H:                
                zs = vis_H + 4
                zw = H - zs - 4
                if zw >= 60:
                    fb[vis_H:H, :] = rgb_to_u32(28, 30, 36)
                    fb[vis_H:H, 0] = fb[vis_H:H, W - 1] = rgb_to_u32(85, 92, 108)
                    fb[vis_H, :] = rgb_to_u32(95, 102, 120)
                    fb[H - 1, :] = rgb_to_u32(75, 82, 96)
                    sw = (zw - 8) // 3
                    fg_c = rgb_to_u32(225, 232, 240)
                    for bi in range(3):
                        by0 = zs + bi * (sw + 4)
                        bw = sw if bi < 2 else (H - 4 - by0)
                        fb[by0:by0 + bw, 4:W - 4] = rgb_to_u32(42, 46, 54)
                        fb[by0:by0 + bw, W - 5] = rgb_to_u32(115, 124, 142)
                        fb[by0, 4:W - 4] = rgb_to_u32(105, 114, 130)
                        fb[by0:by0 + bw, 4] = rgb_to_u32(18, 20, 24)
                        fb[by0 + bw - 1, 4:W - 4] = rgb_to_u32(18, 20, 24)
                        led_c = rgb_to_u32(255, 200, 45) if bi == 1 else rgb_to_u32(255, 130, 20)
                        fb[by0 + 5:by0 + 8, W - 10:W - 7] = led_c
                        cy, cx = by0 + bw // 2, W // 2 - 2
                        if bi == 0:
                            fb[cy - 11:cy - 8, cx - 8:cx + 9] = fg_c
                            for k in range(11): fb[cy - 6 + k, cx - k // 2:cx + k // 2 + 1] = fg_c
                        elif bi == 1:
                            for k in range(11): fb[cy - 10 + k, cx - (10 - k) // 2:cx + (10 - k) // 2 + 1] = fg_c
                            fb[cy + 4:cy + 7, cx - 8:cx + 9] = fg_c
                            fb[cy + 9:cy + 12, cx - 8:cx + 9] = fg_c
                        elif bi == 2:
                            for k in range(11): fb[cy - 10 + k, cx - (10 - k) // 2:cx + (10 - k) // 2 + 1] = fg_c
                            fb[cy + 3:cy + 6, cx - 8:cx + 9] = fg_c
            elif mode_name == "oel_300zx" and vis_H < H:                 
                zs = vis_H + 4
                zw = H - zs - 4
                if zw >= 60:
                    fb[vis_H:H, :] = rgb_to_u32(2, 18, 7)
                    fb[vis_H:H:3, 2:W-2:3] = rgb_to_u32(6, 42, 17)
                    fb[vis_H:H, 0] = fb[vis_H:H, W - 1] = rgb_to_u32(18, 220, 92)
                    fb[vis_H, :] = rgb_to_u32(35, 255, 120)
                    fb[H - 1, :] = rgb_to_u32(18, 220, 92)
                    sw = (zw - 8) // 3
                    fg_v = rgb_to_u32(75, 255, 145)
                    cb_v = rgb_to_u32(20, 235, 98)
                    ci_v = rgb_to_u32(8, 105, 42)
                    for bi in range(3):
                        by0 = zs + bi * (sw + 4)
                        bw = sw if bi < 2 else (H - 4 - by0)
                        fb[by0:by0 + bw, 4:W - 4] = rgb_to_u32(3, 26, 10)
                        fb[by0:by0 + bw:2, 5:W - 5:2] = rgb_to_u32(7, 48, 19)
                        fb[by0:by0 + bw, 3] = fb[by0:by0 + bw, W - 4] = cb_v
                        fb[by0, 3:W - 3] = fb[by0 + bw - 1, 3:W - 3] = cb_v
                        fb[by0 + 2:by0 + bw - 2, 5] = fb[by0 + 2:by0 + bw - 2, W - 6] = ci_v
                        fb[by0 + 2, 5:W - 5] = fb[by0 + bw - 3, 5:W - 5] = ci_v
                        fb[by0 + 5:by0 + 8, W - 9:W - 7] = rgb_to_u32(255, 165, 25) if bi == 1 else rgb_to_u32(15, 175, 70)
                        cy, cx = by0 + bw // 2, W // 2
                        if bi == 0:
                            fb[cy - 11:cy - 8, cx - 8:cx + 9] = fg_v
                            for k in range(11): fb[cy - 6 + k, cx - k // 2:cx + k // 2 + 1] = fg_v
                        elif bi == 1:
                            for k in range(11): fb[cy - 10 + k, cx - (10 - k) // 2:cx + (10 - k) // 2 + 1] = fg_v
                            fb[cy + 4:cy + 7, cx - 8:cx + 9] = fg_v
                            fb[cy + 9:cy + 12, cx - 8:cx + 9] = fg_v
                        elif bi == 2:
                            for k in range(11): fb[cy - 10 + k, cx - (10 - k) // 2:cx + (10 - k) // 2 + 1] = fg_v
                            fb[cy + 3:cy + 6, cx - 8:cx + 9] = fg_v
        if bool(cfg.get("osd_overlay", True)) and os.path.exists("/dev/shm/tb_logs/osd.json"):
            try:
                _oj = json.loads(open("/dev/shm/tb_logs/osd.json").read())
                if time.time() - float(_oj.get("t", 0.0)) < 1.65:
                    _osd_rgb = np.clip(render_osd_slider(H, W, _oj.get("kind", "volume"), _oj.get("pct", 50)) * 255.0, 0, 255).astype(np.uint32)
                    fb[:, :] = (_osd_rgb[:, :, 0] << 16) | (_osd_rgb[:, :, 1] << 8) | _osd_rgb[:, :, 2]
            except Exception:
                pass
        try:
            with open("/dev/shm/tb_preview.tmp", "wb") as pf:
                pf.write(fb.tobytes())
            os.replace("/dev/shm/tb_preview.tmp", "/dev/shm/tb_preview.bin")
        except Exception:
            pass
        if cfg.get("oled_pixel_shift", True):
            _ps_step = int(time.monotonic() // 120) % 8
            _ps_offs = ((0, 0), (2, 0), (2, 1), (0, 2), (-2, 1), (-2, 0), (-2, -1), (0, -2))
            _dy, _dx = _ps_offs[_ps_step]
            if _dy != 0 or _dx != 0:
                fb[:] = np.roll(fb, (_dy, _dx), axis=(0, 1))
        if cfg.get("crt_effect", False):
            _crt_i = max(10, min(100, int(cfg.get("crt_intensity", 55)))) / 100.0
            _rc = (fb[:, :] >> 16) & 0xFF
            _gc = (fb[:, :] >> 8) & 0xFF
            _bc = fb[:, :] & 0xFF
            _sh = 2 if _crt_i >= 0.45 else 1
            _rc = np.roll(_rc, -_sh, axis=0)
            _bc = np.roll(_bc, _sh, axis=0)
            _fw, _fh = fb.shape
            _scan = np.ones((1, _fh), dtype=np.uint32) * 100
            _scan[0, 1::2] = int(100 * (1.0 - 0.65 * _crt_i))
            _grille = np.ones((_fw, 1), dtype=np.uint32) * 100
            _grille[2::3, 0] = int(100 * (1.0 - 0.30 * _crt_i))
            _mask = (_grille * _scan) // 100
            _rc = (_rc * _mask) // 100
            _gc = (_gc * _mask) // 100
            _bc = (_bc * _mask) // 100
            _beam_x = int((time.monotonic() * 48.0) % fb.shape[1])
            _rc[:, _beam_x:_beam_x + 2] = np.minimum(255, _rc[:, _beam_x:_beam_x + 2] + int(28 * _crt_i))
            _gc[:, _beam_x:_beam_x + 2] = np.minimum(255, _gc[:, _beam_x:_beam_x + 2] + int(32 * _crt_i))
            _bc[:, _beam_x:_beam_x + 2] = np.minimum(255, _bc[:, _beam_x:_beam_x + 2] + int(36 * _crt_i))
            fb[:, :] = (_rc << 16) | (_gc << 8) | _bc
        _tb_bri_mul = max(5, min(100, int(cfg.get("tb_brightness", 100))))
        if _tb_bri_mul < 100:
            _u8 = fb.view(np.uint8)
            _u8[:] = (_u8.astype(np.uint16) * _tb_bri_mul // 100).astype(np.uint8)
        if "_dirty_ba" not in globals(): globals()["_dirty_ba"] = bytearray(dirty)
        fcntl.ioctl(fd, 0xC01864B1, globals()["_dirty_ba"])
        _use_eco = int(cfg.get("target_fps", 60)) <= 30
        if not _use_eco and cfg.get("auto_bat_eco", True):
            if time.monotonic() - globals().get("_bat_chk_t", 0.0) > 5.0:
                globals()["_bat_chk_t"] = time.monotonic()
                _on_bat = False
                try:
                    import glob as _gb
                    for _bf in _gb.glob("/sys/class/power_supply/BAT*/status"):
                        if open(_bf).read().strip().lower() == "discharging":
                            _on_bat = True
                            break
                except Exception:
                    pass
                globals()["_is_on_bat"] = _on_bat
            _use_eco = globals().get("_is_on_bat", False)
        _target_dt = 0.0333 if _use_eco else 0.0166
        _now_f = time.monotonic()
        _prev_f = globals().get("_frame_ts", _now_f)
        _rem_s = _target_dt - (_now_f - _prev_f)
        if _rem_s > 0.001:
            time.sleep(_rem_s)
        globals()["_frame_ts"] = time.monotonic()
if __name__ == "__main__":
    try:
        run_visualizer()
    except Exception:
        with open(ERR_PATH, "w", encoding="utf-8") as ef:
            ef.write(traceback.format_exc())
        raise
