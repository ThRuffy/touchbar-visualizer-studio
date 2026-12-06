import time, os, json
import threading as _th_oel
_OEL_TRACK_CACHE = {"title": "1. CRUSHER-P - ECHO (3:50)", "sec": 0.0, "ts": 0.0}
def _oel_bg_playerctl_loop():
    import time as _t, os as _os, pwd as _pwd, subprocess as _sp
    while True:
        try:
            for p in _pwd.getpwall():
                if 1000 <= p.pw_uid < 60000 and _os.path.exists(f"/run/user/{p.pw_uid}/bus"):
                    out_w = _sp.check_output(
                        ["runuser", "-u", p.pw_name, "--", "env",
                         f"DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/{p.pw_uid}/bus",
                         "playerctl", "metadata", "--format", "{{title}} - {{artist}}|{{position}}"],
                        stderr=_sp.DEVNULL, timeout=0.4
                    ).decode("utf-8", "ignore").strip()
                    if out_w and "|" in out_w:
                        t_part, p_part = out_w.split("|", 1)
                        if t_part.strip(" -"):
                            _OEL_TRACK_CACHE["title"] = t_part.strip(" -").upper()
                        if p_part.strip().isdigit():
                            _OEL_TRACK_CACHE["sec"] = int(p_part.strip()) / 1_000_000.0
                            _OEL_TRACK_CACHE["ts"] = _t.monotonic()
                    break
        except Exception:
            pass
        _t.sleep(1.5)
_th_oel.Thread(target=_oel_bg_playerctl_loop, daemon=True).start()
from oel_custom import render_custom_oel
from oel_ticker import overlay_oel_ticker
import numpy as np
OEL_ORIG_RGB = {
    "oel_demo": (20, 235, 255), "oel_dolphins": (20, 235, 255), "oel_highway": (20, 235, 255),
    "oel_starfield": (80, 210, 255), "oel_city": (20, 235, 255), "oel_f1": (0, 240, 220),
    "oel_heli": (30, 230, 255), "oel_train": (40, 225, 255), "oel_aquarium": (0, 245, 210),
    "oel_jet_hud": (40, 255, 140), "oel_sphere": (20, 235, 255), "oel_cube": (50, 220, 255),
    "oel_tunnel": (0, 200, 255), "oel_terrain": (20, 240, 230), "oel_horses": (255, 185, 30),
    "oel_shuttle": (255, 165, 25), "oel_satellite": (70, 220, 255), "oel_lightning": (255, 65, 55),
    "oel_atom": (255, 80, 50), "oel_sonar": (255, 70, 60), "oel_vu_meter": (45, 255, 130),
    "oel_speedo": (255, 175, 25), "oel_surfer": (25, 230, 255), "oel_pyramids": (60, 215, 255),
    "oel_arcade": (50, 255, 150),
}
def _oel_line(grid, y0, x0, y1, x1, val=1.0):
    gw, gh = grid.shape
    st = max(abs(int(y1) - int(y0)), abs(int(x1) - int(x0)), 1)
    ys, xs = np.linspace(y0, y1, st + 1).astype(np.int32), np.linspace(x0, x1, st + 1).astype(np.int32)
    m = (ys >= 0) & (ys < gw) & (xs >= 0) & (xs < gh)
    grid[ys[m], xs[m]] = np.maximum(grid[ys[m], xs[m]], val)
def render_pioneer_oel(fb, vis_H, mode_name, vals, now_m, cfg, r_m, g_m, b_m, W, rgb_to_u32):
    st = getattr(render_pioneer_oel, "st", None)
    if st is None:
        rng = np.random.default_rng(6400)
        stars = np.column_stack([rng.uniform(-1.0, 1.0, 100), rng.uniform(-1.0, 1.0, 100), rng.uniform(0.05, 1.0, 100)])
        st = {"t0": now_m, "phase": 0.0, "demo_idx": 0, "demo_t": now_m, "stars": stars, "bld_w": rng.integers(8, 22, 60), "bld_h": rng.integers(5, 16, 60), "win_mask": rng.random((60, 16, 22)) > 0.48}
        render_pioneer_oel.st = st
    dt = min(0.1, max(0.001, now_m - st["t0"])); st["t0"] = now_m
    bass, mid, high = float(np.mean(vals[:12])) / 255.0, float(np.mean(vals[12:36])) / 255.0, float(np.mean(vals[36:])) / 255.0
    spd, br = float(cfg.get("oel_speed", 1.0)), float(cfg.get("oel_bass", 1.0))
    st["phase"] += dt * spd * (1.0 + bass * br * 2.0); ph = st["phase"]
    sc = mode_name if mode_name in ("oel_hotline", "oel_300zx", "oel_cassette", "oel_sysmon", "oel_winamp") else (cfg.get("oel_scene", "oel_dolphins") if mode_name == "oel_studio" else mode_name)
    if sc == "oel_demo":
        all_ids = [k for k in OEL_ORIG_RGB if k != "oel_demo"]
        if now_m - st["demo_t"] > 10.0: st["demo_t"] = now_m; st["demo_idx"] = (st["demo_idx"] + 1) % len(all_ids)
        sc = all_ids[st["demo_idx"]]
    if str(sc).startswith("custom:"):
        render_custom_oel(fb, vis_H, sc.split(":", 1)[1], now_m, cfg, r_m, g_m, b_m, W, rgb_to_u32, overlay_oel_ticker)
        return
    px_sz = max(2, min(5, int(cfg.get("oel_pixel", 3))))
    gh, gw = W // px_sz, max(20, vis_H // px_sz)
    grid = np.zeros((gw, gh), dtype=np.float32)
    if sc == "oel_winamp":
        import os as _os, pwd as _pwd, subprocess as _sp
        rgb = np.zeros((gw, gh, 3), dtype=np.float32)
        wa_bg = np.array([0.21, 0.23, 0.31], dtype=np.float32)
        wa_panel = np.array([0.27, 0.30, 0.40], dtype=np.float32)
        wa_hi = np.array([0.55, 0.60, 0.74], dtype=np.float32)
        wa_lo = np.array([0.08, 0.09, 0.13], dtype=np.float32)
        wa_lcd = np.array([0.11, 0.13, 0.19], dtype=np.float32)
        wa_green = np.array([0.14, 0.98, 0.30], dtype=np.float32)
        wa_green_d = np.array([0.05, 0.36, 0.12], dtype=np.float32)
        wa_yel = np.array([0.98, 0.85, 0.14], dtype=np.float32)
        wa_gold = np.array([0.85, 0.68, 0.22], dtype=np.float32)
        wa_red = np.array([1.0, 0.22, 0.14], dtype=np.float32)
        wa_white = np.array([0.96, 0.98, 1.0], dtype=np.float32)
        rgb[:, :] = wa_bg
        rgb[:, 1::2] = wa_bg * 0.90
        if gh > 14:
            rgb[:, gh - 4:gh - 1] = wa_panel
            rgb[4:gw - 4:3, gh - 3] = wa_gold
            rgb[4:gw - 4:3, gh - 2] = wa_hi
        rgb[:, 0] = wa_lo; rgb[:, gh - 1] = wa_hi
        rgb[0, :] = wa_hi; rgb[gw - 1, :] = wa_lo
        dt_w = min(0.1, max(0.0, now_m - st.get("wa_last_t", now_m)))
        st["wa_last_t"] = now_m
        is_play = (float(np.mean(vals)) / 255.0) > 0.02
        if is_play:
            st["wa_sec"] = st.get("wa_sec", 0.0) + dt_w
        if _OEL_TRACK_CACHE["title"]:
            st["wa_title"] = _OEL_TRACK_CACHE["title"]
        if _OEL_TRACK_CACHE["ts"] > 0 and now_m - _OEL_TRACK_CACHE["ts"] < 2.0:
            st["wa_sec"] = _OEL_TRACK_CACHE["sec"] + (now_m - _OEL_TRACK_CACHE["ts"])
        s1, s2 = int(gw * 0.34), int(gw * 0.71)
        top_y = gh - 5 if gh > 14 else gh - 2
        bot_y = 2
        for sep in (s1, s2):
            rgb[sep, bot_y:top_y] = wa_lo
            rgb[sep + 1, bot_y:top_y] = wa_hi
        lx0, lx1 = 4, s1 - 3
        rgb[lx0:lx1, bot_y:top_y] = wa_lcd
        rgb[lx0:lx1, bot_y] = wa_hi; rgb[lx0:lx1, top_y - 1] = wa_lo
        DIG_W = {
            0:(1,1,1,1,1,1,0), 1:(0,1,1,0,0,0,0), 2:(1,1,0,1,1,0,1), 3:(1,1,1,1,0,0,1),
            4:(0,1,1,0,0,1,1), 5:(1,0,1,1,0,1,1), 6:(1,0,1,1,1,1,1), 7:(1,1,1,0,0,0,0),
            8:(1,1,1,1,1,1,1), 9:(1,1,1,1,0,1,1)
        }
        def draw_wa_dig(y0, x0, d, col):
            sg = DIG_W.get(d, DIG_W[0])
            if sg[0] and x0 + 6 < top_y: rgb[y0:y0+4, x0+6] = col
            if sg[1] and y0 + 3 < gw: rgb[y0+3, x0+3:x0+7] = col
            if sg[2] and y0 + 3 < gw: rgb[y0+3, x0:x0+4] = col
            if sg[3]: rgb[y0:y0+4, x0] = col
            if sg[4]: rgb[y0, x0:x0+4] = col
            if sg[5]: rgb[y0, x0+3:x0+7] = col
            if sg[6] and x0 + 3 < top_y: rgb[y0:y0+4, x0+3] = col
        sec_i = int(st.get("wa_sec", 0))
        mm, ss = (sec_i // 60) % 100, sec_i % 60
        if lx1 - lx0 > 40 and top_y - bot_y > 10:
            for k_o in range(bot_y + 2, top_y - 2, 2):
                rgb[lx0 + 2, k_o] = wa_hi
            if is_play:
                for k in range(3):
                    rgb[lx0 + 5 + k, top_y - 7 + k // 2:top_y - 3 - k // 2] = wa_green
            draw_wa_dig(lx0 + 10, top_y - 9, mm // 10, wa_green)
            draw_wa_dig(lx0 + 15, top_y - 9, mm % 10, wa_green)
            rgb[lx0 + 20, top_y - 4] = rgb[lx0 + 20, top_y - 7] = wa_green
            draw_wa_dig(lx0 + 22, top_y - 9, ss // 10, wa_green)
            draw_wa_dig(lx0 + 27, top_y - 9, ss % 10, wa_green)
        sp_y0, sp_y1 = lx0 + 34, lx1 - 2
        n_bars = 18
        peaks_w = st.setdefault("wa_peaks", [0.0] * n_bars)
        if sp_y1 - sp_y0 > n_bars * 2 and top_y - bot_y > 8:
            bw = max(2, (sp_y1 - sp_y0) // n_bars)
            max_h = max(4, top_y - bot_y - 2)
            for bi in range(n_bars):
                b_idx = min(len(vals) - 1, int((bi / float(n_bars)) * len(vals) * 0.85))
                lvl = min(1.0, (float(vals[b_idx]) / 255.0) * br)
                peaks_w[bi] = lvl if lvl >= peaks_w[bi] else max(0.0, peaks_w[bi] - dt_w * 0.85)
                by0 = sp_y0 + bi * bw
                by1 = min(sp_y1, by0 + max(1, bw - 1))
                bh = int(lvl * max_h)
                for xi in range(bh):
                    frac = xi / float(max_h)
                    col_b = wa_red if frac > 0.78 else (wa_yel if frac > 0.48 else wa_green)
                    rgb[by0:by1, bot_y + 1 + xi] = col_b
                pk_x = bot_y + 1 + min(max_h - 1, int(peaks_w[bi] * max_h))
                rgb[by0:by1, pk_x] = wa_white
        FONT_WA = {
            'A':(2,5,7,5,5),'B':(6,5,6,5,6),'C':(3,4,4,4,3),'D':(6,5,5,5,6),'E':(7,4,6,4,7),
            'F':(7,4,6,4,4),'G':(3,4,5,5,3),'H':(5,5,7,5,5),'I':(7,2,2,2,7),'J':(1,1,1,5,2),
            'K':(5,5,6,5,5),'L':(4,4,4,4,7),'M':(5,7,5,5,5),'N':(5,7,7,5,5),'O':(2,5,5,5,2),
            'P':(6,5,6,4,4),'Q':(2,5,5,6,3),'R':(6,5,6,5,5),'S':(3,4,2,1,6),'T':(7,2,2,2,2),
            'U':(5,5,5,5,7),'V':(5,5,5,5,2),'W':(5,5,5,7,5),'X':(5,5,2,5,5),'Y':(5,5,2,2,2),
            'Z':(7,1,2,4,7),'0':(7,5,5,5,7),'1':(2,6,2,2,7),'2':(6,1,2,4,7),'3':(6,1,6,1,6),
            '4':(5,5,7,1,1),'5':(7,4,6,1,6),'6':(3,4,6,5,2),'7':(7,1,2,4,4),'8':(7,5,7,5,7),
            '9':(7,5,7,1,6),'-':(0,0,7,0,0),':':(0,2,0,2,0),'.':(0,0,0,0,2),'*':(5,2,7,2,5),
            ' ':(0,0,0,0,0),'А':(2,5,7,5,5),'Б':(7,4,6,5,6),'В':(6,5,6,5,6),'Г':(7,4,4,4,4),
            'Д':(3,5,5,7,5),'Е':(7,4,6,4,7),'Ж':(5,7,2,7,5),'З':(6,1,2,1,6),'И':(5,5,7,5,5),
            'Й':(2,5,7,5,5),'К':(5,5,6,5,5),'Л':(3,5,5,5,5),'М':(5,7,5,5,5),'Н':(5,5,7,5,5),
            'О':(2,5,5,5,2),'П':(7,5,5,5,5),'Р':(6,5,6,4,4),'С':(3,4,4,4,3),'Т':(7,2,2,2,2),
            'У':(5,5,3,1,6),'Ф':(2,7,7,2,2),'Х':(5,5,2,5,5),'Ц':(5,5,5,7,1),'Ч':(5,5,7,1,1),
            'Ш':(5,5,5,5,7),'Щ':(5,5,5,7,1),'Ы':(4,4,6,5,6),'Ь':(4,4,6,5,6),'Э':(6,1,3,1,6),
            'Ю':(5,7,7,7,5),'Я':(3,5,3,5,5)
        }
        def draw_wa_str(y_start, x_top, y_min, y_max, txt, col):
            cy = y_start
            for ch in txt:
                if cy >= y_max: break
                if cy + 3 > y_min:
                    gl = FONT_WA.get(ch, FONT_WA[' '])
                    for ri, rb in enumerate(gl):
                        xr = x_top - ri
                        if bot_y < xr < top_y:
                            for ci in range(3):
                                if (rb >> (2 - ci)) & 1 and y_min <= cy + ci < y_max:
                                    rgb[cy + ci, xr] = col
                cy += 4
        mx0, mx1 = s1 + 4, s2 - 3
        mid_x = (bot_y + top_y) // 2 + 1
        rgb[mx0:mx1, mid_x:top_y] = wa_lcd
        rgb[mx0:mx1, mid_x] = wa_hi; rgb[mx0:mx1, top_y - 1] = wa_lo
        trk_s = st.get("wa_title", "1. CRUSHER-P - ECHO (3:50)") + "   ***   "
        span_px = len(trk_s) * 4
        scroll_off = int(now_m * 16.0) % max(1, span_px)
        draw_wa_str(mx0 + 3 - scroll_off, top_y - 2, mx0 + 2, mx1 - 2, trk_s + trk_s, wa_green)
        draw_wa_str(mx0 + 3, mid_x - 2, mx0 + 2, mx1 - 2, "128KBPS 48KHZ", wa_green)
        draw_wa_str(mx1 - 26, mid_x - 2, mx0 + 2, mx1 - 2, "STEREO", wa_green if is_play else wa_green_d)
        sl_y0, sl_y1 = mx0 + 3, mx1 - 3
        if sl_y1 > sl_y0 + 10 and mid_x - 7 > bot_y:
            rgb[sl_y0:sl_y1, bot_y + 2] = wa_lo
            rgb[sl_y0:sl_y1, bot_y + 3] = wa_yel
            knob_y = sl_y0 + int(((sl_y1 - sl_y0 - 4) * min(100, int(cfg.get("tb_brightness", 100)))) / 100.0)
            rgb[knob_y:knob_y + 4, bot_y + 1:bot_y + 5] = wa_hi
            rgb[knob_y + 1:knob_y + 3, bot_y + 2:bot_y + 4] = wa_gold
        rx0, rx1 = s2 + 4, gw - 4
        if rx1 - rx0 > 24 and top_y - bot_y > 10:
            rgb[rx0:rx1, bot_y:top_y] = wa_lcd
            rgb[rx0:rx1, bot_y] = wa_hi; rgb[rx0:rx1, top_y - 1] = wa_lo
            cur_t = st.get("wa_title", "1. CRUSHER-P - ECHO")[:18]
            draw_wa_str(rx0 + 3, top_y - 2, rx0 + 2, rx1 - 3, "1. " + cur_t, wa_white)
            draw_wa_str(rx0 + 3, top_y - 8, rx0 + 2, rx1 - 3, "2. M83 - MIDNIGHT CITY", wa_green)
            rgb[rx1 - 3:rx1 - 1, bot_y + 2:top_y - 2] = wa_panel
            rgb[rx1 - 3:rx1 - 1, top_y - 6:top_y - 3] = wa_gold
        cmode = cfg.get("oel_color_mode", "orig")
        if cmode != "orig":
            lum = np.mean(rgb, axis=2, keepdims=True)
            if cmode == "wallpaper": cr, cg, cb = r_m / 255.0, g_m / 255.0, b_m / 255.0
            else:
                hx = cfg.get("oel_custom_color", "#1eff46").lstrip("#")
                cr, cg, cb = int(hx[0:2], 16) / 255.0, int(hx[2:4], 16) / 255.0, int(hx[4:6], 16) / 255.0
            rgb = lum * np.array([cr, cg, cb], dtype=np.float32)
        u32 = ((np.clip(rgb[:, :, 0] * 255, 0, 255).astype(np.uint32) << 16) | (np.clip(rgb[:, :, 1] * 255, 0, 255).astype(np.uint32) << 8) | np.clip(rgb[:, :, 2] * 255, 0, 255).astype(np.uint32))
        up = np.repeat(np.repeat(u32, px_sz, axis=0), px_sz, axis=1)
        uh, uw = min(vis_H, up.shape[0]), min(W, up.shape[1])
        fb[:uh, :uw] = up[:uh, :uw]
        return
    if sc == "oel_sysmon":
        import os as _os, glob as _glob
        rgb = np.zeros((gw, gh, 3), dtype=np.float32)
        bg_c = np.array([0.015, 0.022, 0.035], dtype=np.float32)
        grid_c = np.array([0.035, 0.06, 0.095], dtype=np.float32)
        brd_c = np.array([0.18, 0.42, 0.58], dtype=np.float32)
        c_cyan = np.array([0.15, 0.92, 1.0], dtype=np.float32)
        c_cyan_d = np.array([0.04, 0.20, 0.28], dtype=np.float32)
        c_green = np.array([0.16, 1.0, 0.52], dtype=np.float32)
        c_amb = np.array([1.0, 0.72, 0.14], dtype=np.float32)
        c_red = np.array([1.0, 0.24, 0.20], dtype=np.float32)
        c_dim = np.array([0.05, 0.09, 0.14], dtype=np.float32)
        rgb[:, :] = bg_c
        rgb[::4, 2:gh - 2:4] = grid_c
        rgb[:, 0] = rgb[:, gh - 1] = brd_c
        rgb[0, :] = rgb[gw - 1, :] = brd_c
        if now_m - st.get("sm_poll", 0.0) > 0.6:
            st["sm_poll"] = now_m
            try:
                cur_times = []
                with open("/proc/stat", "r") as f:
                    for line in f:
                        if line.startswith("cpu") and line[3:4].isdigit():
                            parts = [int(x) for x in line.split()[1:8]]
                            idle = parts[3] + (parts[4] if len(parts) > 4 else 0)
                            cur_times.append((sum(parts), idle))
                prev_times = st.get("sm_prev_cpu", cur_times)
                loads = []
                for (t1, i1), (t0, i0) in zip(cur_times, prev_times):
                    dt_t = max(1, t1 - t0)
                    loads.append(max(0.0, min(1.0, 1.0 - max(0, i1 - i0) / float(dt_t))))
                st["sm_prev_cpu"] = cur_times
                if loads:
                    st["sm_cores"] = loads
                    st["sm_cpu"] = sum(loads) / len(loads)
            except Exception:
                pass
            try:
                freqs = []
                for fp in _glob.glob("/sys/devices/system/cpu/cpu*/cpufreq/scaling_cur_freq"):
                    freqs.append(int(open(fp).read().strip()) / 1_000_000.0)
                if freqs:
                    st["sm_ghz"] = max(freqs)
            except Exception:
                st["sm_ghz"] = 2.4
            try:
                mem = {}
                with open("/proc/meminfo", "r") as f:
                    for line in f:
                        k, v = line.split(":")
                        mem[k] = int(v.strip().split()[0])
                tot_m = max(1, mem.get("MemTotal", 1))
                avail_m = mem.get("MemAvailable", mem.get("MemFree", 0))
                used_m = max(0, tot_m - avail_m)
                st["sm_ram"] = max(0.0, min(1.0, used_m / float(tot_m)))
                st["sm_ram_gb"] = used_m / (1024.0 * 1024.0)
            except Exception:
                pass
            try:
                temps = []
                for tp in _glob.glob("/sys/class/thermal/thermal_zone*/temp"):
                    v = int(open(tp).read().strip())
                    if 15000 < v < 115000:
                        temps.append(v / 1000.0)
                if temps:
                    st["sm_temp"] = int(round(max(temps)))
            except Exception:
                pass
            try:
                rx_b, tx_b = 0, 0
                with open("/proc/net/dev") as f:
                    for ln in f.readlines()[2:]:
                        if ":" in ln and not ln.strip().startswith("lo:"):
                            pts = ln.split(":")[1].split()
                            rx_b += int(pts[0]); tx_b += int(pts[8])
                prx, ptx = st.get("sm_prx", rx_b), st.get("sm_ptx", tx_b)
                st["sm_rx_act"] = min(1.0, max(0, rx_b - prx) / 150000.0)
                st["sm_tx_act"] = min(1.0, max(0, tx_b - ptx) / 80000.0)
                st["sm_prx"], st["sm_ptx"] = rx_b, tx_b
            except Exception:
                pass
            try:
                for bp in _glob.glob("/sys/class/power_supply/BAT*"):
                    cap_f = _os.path.join(bp, "capacity")
                    st_f = _os.path.join(bp, "status")
                    pw_f = _os.path.join(bp, "power_now")
                    cu_f = _os.path.join(bp, "current_now")
                    vo_f = _os.path.join(bp, "voltage_now")
                    if _os.path.exists(cap_f):
                        st["sm_bat"] = int(open(cap_f).read().strip())
                    if _os.path.exists(st_f):
                        st["sm_chg"] = open(st_f).read().strip().lower() in ("charging", "full")
                    watts = 0
                    if _os.path.exists(pw_f):
                        watts = int(round(int(open(pw_f).read().strip()) / 1_000_000.0))
                    elif _os.path.exists(cu_f) and _os.path.exists(vo_f):
                        watts = int(round((int(open(cu_f).read().strip()) * int(open(vo_f).read().strip())) / 1e12))
                    st["sm_watts"] = max(0, min(99, watts))
                    break
            except Exception:
                pass
            hist = st.get("sm_hist", [])
            hist.append((st.get("sm_cpu", 0.1), st.get("sm_ram", 0.3)))
            if len(hist) > 140:
                hist = hist[-140:]
            st["sm_hist"] = hist
        FONT_M = {
            'C':(3,4,4,4,3),'P':(6,5,6,4,4),'U':(5,5,5,5,7),'R':(6,5,6,5,5),'A':(2,5,7,5,5),
            'M':(5,7,5,5,5),'T':(7,2,2,2,2),'E':(7,4,6,4,7),'B':(6,5,6,5,6),'G':(3,4,5,5,3),
            'W':(5,5,5,7,5),'H':(5,5,7,5,5),'Z':(7,1,2,4,7),'X':(5,5,2,5,5),'N':(5,7,7,5,5),
            '0':(7,5,5,5,7),'1':(2,6,2,2,7),'2':(6,1,2,4,7),'3':(6,1,6,1,6),'4':(5,5,7,1,1),
            '5':(7,4,6,1,6),'6':(3,4,6,5,2),'7':(7,1,2,4,4),'8':(7,5,7,5,7),'9':(7,5,7,1,6),
            '%':(5,1,2,4,5),'.':(0,0,0,0,2),'°':(2,5,2,0,0),' ':(0,0,0,0,0)
        }
        def draw_mtxt(y0, x_top, y_max, text_s, col):
            cy_t = y0
            for ch in text_s:
                if cy_t + 3 >= y_max:
                    break
                gl = FONT_M.get(ch, FONT_M[' '])
                for r_i, bits in enumerate(gl):
                    px_r = x_top - r_i
                    if 1 <= px_r < gh - 1:
                        for c_i in range(3):
                            if (bits >> (2 - c_i)) & 1:
                                rgb[cy_t + c_i, px_r] = col
                cy_t += 4
        s1, s2, s3 = int(gw * 0.27), int(gw * 0.61), int(gw * 0.82)
        for sep in (s1, s2, s3):
            rgb[sep, 1:gh - 1] = brd_c
            if sep + 1 < gw:
                rgb[sep + 1, 1:gh - 1] = c_dim
        cpu_pct = int(round(st.get("sm_cpu", 0.1) * 100))
        ghz_v = st.get("sm_ghz", 2.4)
        cpu_col = c_red if cpu_pct >= 85 else (c_amb if cpu_pct >= 60 else c_cyan)
        draw_mtxt(4, gh - 3, s1 - 2, f"CPU {cpu_pct}%", cpu_col)
        draw_mtxt(4, gh - 10, s1 - 2, f"{ghz_v:.1f}GHZ", c_amb)
        cores = st.get("sm_cores", [0.15, 0.2, 0.1, 0.25])
        c_y0, c_y1 = 4, s1 - 3
        cw = max(3, (c_y1 - c_y0) // max(1, len(cores)) - 1)
        max_ch = max(4, gh - 18)
        for ci, cl in enumerate(cores):
            yy0 = c_y0 + ci * (cw + 1)
            yy1 = min(c_y1, yy0 + cw)
            if yy1 > yy0:
                fh = int(2 + cl * max_ch)
                cc = c_red if cl > 0.8 else (c_amb if cl > 0.55 else c_cyan)
                for x in range(2, 2 + max_ch, 2):
                    rgb[yy0:yy1, x] = cc if x <= fh else c_dim
                if fh > 3:
                    rgb[yy0:yy1, min(gh - 17, 2 + fh)] = [0.9, 1.0, 1.0]
        hist = st.get("sm_hist", [(0.1, 0.3)])
        gx0, gx1 = s1 + 4, s2 - 14
        span_g = max(1, gx1 - gx0)
        g_top = gh - 4
        for i in range(span_g):
            h_idx = int((i / float(span_g)) * len(hist))
            c_v, r_v = hist[min(len(hist) - 1, h_idx)]
            yy = gx0 + i
            xc = min(g_top, max(2, int(2 + c_v * (g_top - 2))))
            xr = min(g_top, max(2, int(2 + r_v * (g_top - 2))))
            rgb[yy, 2:xc] = c_cyan_d
            rgb[yy, xc] = c_cyan
            rgb[yy, xr] = np.maximum(rgb[yy, xr], c_amb)
        rx_h = int(2 + st.get("sm_rx_act", 0.05) * (gh - 6))
        tx_h = int(2 + st.get("sm_tx_act", 0.05) * (gh - 6))
        for x in range(2, gh - 3, 2):
            rgb[s2 - 10:s2 - 7, x] = c_green if x <= rx_h else c_dim
            rgb[s2 - 5:s2 - 2, x] = c_amb if x <= tx_h else c_dim
        ram_pct = int(round(st.get("sm_ram", 0.35) * 100))
        ram_gb = st.get("sm_ram_gb", 3.2)
        temp_v = st.get("sm_temp", 48)
        r_col = c_red if ram_pct >= 88 else (c_amb if ram_pct >= 70 else c_green)
        t_col = c_red if temp_v >= 82 else (c_amb if temp_v >= 65 else c_cyan)
        draw_mtxt(s2 + 4, gh - 3, s3 - 2, f"RAM {ram_gb:.1f}G", r_col)
        draw_mtxt(s2 + 4, gh - 10, s3 - 2, f"TMP {temp_v}°C", t_col)
        bar_y0, bar_y1 = s2 + 4, s3 - 4
        bw_len = max(6, bar_y1 - bar_y0)
        if gh > 18:
            rf = int(bw_len * (ram_pct / 100.0))
            for y_s in range(bar_y0, bar_y1, 2):
                rgb[y_s, 8:11] = r_col if (y_s - bar_y0) <= rf else c_dim
            tf = int(bw_len * max(0.0, min(1.0, (temp_v - 30.0) / 68.0)))
            for y_s in range(bar_y0, bar_y1, 2):
                rgb[y_s, 3:6] = t_col if (y_s - bar_y0) <= tf else c_dim
        bat_v = st.get("sm_bat", 85)
        is_chg = st.get("sm_chg", False)
        watts = st.get("sm_watts", 12)
        b_col = c_red if bat_v <= 15 else (c_amb if is_chg else c_green)
        draw_mtxt(s3 + 4, gh - 3, gw - 2, f"BAT {bat_v}%", b_col)
        draw_mtxt(s3 + 4, gh - 10, gw - 2, f"{watts}W", c_amb if is_chg else c_cyan)
        by0, by1 = s3 + 4, gw - 6
        if by1 > by0 + 10 and gh > 18:
            rgb[by0:by1, 3:10] = c_dim
            rgb[by0:by1, 3] = rgb[by0:by1, 9] = brd_c
            rgb[by0, 3:10] = rgb[by1 - 1, 3:10] = brd_c
            rgb[by1:by1 + 2, 5:8] = brd_c
            fill_b = int(((by1 - by0 - 2) * bat_v) / 100.0)
            if fill_b > 0:
                rgb[by0 + 1:by0 + 1 + fill_b, 4:9] = b_col
            if is_chg:
                mb = (by0 + by1) // 2
                rgb[mb - 2:mb + 3, 5:8] = [1.0, 0.95, 0.4]
        cmode = cfg.get("oel_color_mode", "orig")
        if cmode != "orig":
            lum = np.mean(rgb, axis=2, keepdims=True)
            if cmode == "wallpaper": cr, cg, cb = r_m / 255.0, g_m / 255.0, b_m / 255.0
            else:
                hx = cfg.get("oel_custom_color", "#38e8ff").lstrip("#")
                cr, cg, cb = int(hx[0:2], 16) / 255.0, int(hx[2:4], 16) / 255.0, int(hx[4:6], 16) / 255.0
            rgb = lum * np.array([cr, cg, cb], dtype=np.float32)
        u32 = ((np.clip(rgb[:, :, 0] * 255, 0, 255).astype(np.uint32) << 16) | (np.clip(rgb[:, :, 1] * 255, 0, 255).astype(np.uint32) << 8) | np.clip(rgb[:, :, 2] * 255, 0, 255).astype(np.uint32))
        up = np.repeat(np.repeat(u32, px_sz, axis=0), px_sz, axis=1)
        uh, uw = min(vis_H, up.shape[0]), min(W, up.shape[1])
        fb[:uh, :uw] = up[:uh, :uw]
        return
    if sc == "oel_cassette":
        import time as _tm, os as _os, pwd as _pwd, subprocess as _sp
        rgb = np.zeros((gw, gh, 3), dtype=np.float32)
        c_metal = np.array([0.12, 0.13, 0.15], dtype=np.float32)
        c_panel = np.array([0.08, 0.09, 0.11], dtype=np.float32)
        c_dark = np.array([0.02, 0.02, 0.025], dtype=np.float32)
        c_shell = np.array([0.15, 0.16, 0.19], dtype=np.float32)
        c_edge = np.array([0.42, 0.45, 0.52], dtype=np.float32)
        amb_hi = np.array([1.0, 0.80, 0.20], dtype=np.float32)
        amb_main = np.array([1.0, 0.54, 0.08], dtype=np.float32)
        amb_dim = np.array([0.24, 0.11, 0.02], dtype=np.float32)
        amb_bg = np.array([0.09, 0.04, 0.008], dtype=np.float32)
        tape_col = np.array([0.38, 0.18, 0.06], dtype=np.float32)
        rgb[:, :] = c_metal
        rgb[::2, 1:gh - 1:2] = c_metal * 1.12
        rgb[:, 0] = c_edge; rgb[:, gh - 1] = c_edge
        rgb[0, :] = c_edge; rgb[gw - 1, :] = c_edge
        dt_c = min(0.1, max(0.0, now_m - st.get("cas_last_t", now_m)))
        st["cas_last_t"] = now_m
        energy_c = float(np.mean(vals)) / 255.0
        is_play = energy_c > 0.02
        spd_c = (1.8 + (bass * 2.4 + mid * 1.5) * br) if is_play else 0.0
        st["cas_ang"] = st.get("cas_ang", 0.0) + dt_c * spd_c * float(cfg.get("oel_speed", 1.0))
        if is_play:
            st["cas_sec"] = st.get("cas_sec", 0.0) + dt_c
        ang_r = st["cas_ang"]
        s_left_end = int(gw * 0.26)
        s_right_start = int(gw * 0.56)
        for sep in (s_left_end, s_right_start):
            rgb[sep, 1:gh - 1] = c_edge
            rgb[sep + 1, 1:gh - 1] = c_dark
        lx0, lx1 = 4, s_left_end - 3
        ly0, ly1 = 3, gh - 3
        if lx1 - lx0 > 35 and ly1 - ly0 > 12:
            rgb[lx0:lx1, ly0:ly1] = amb_bg
            rgb[lx0:lx1:2, ly0:ly1:2] = amb_dim * 0.65
            rgb[lx0:lx1, ly0] = rgb[lx0:lx1, ly1 - 1] = amb_main * 0.85
            rgb[lx0, ly0:ly1] = rgb[lx1 - 1, ly0:ly1] = amb_main * 0.85
            if now_m - st.get("cas_trk_poll", 0.0) > 1.2:
                st["cas_trk_poll"] = now_m
                found_t = ""
                try:
                    for p in _pwd.getpwall():
                        if 1000 <= p.pw_uid < 60000 and _os.path.exists(f"/run/user/{p.pw_uid}/bus"):
                            env_u = _os.environ.copy()
                            env_u["DBUS_SESSION_BUS_ADDRESS"] = f"unix:path=/run/user/{p.pw_uid}/bus"
                            env_u["XDG_RUNTIME_DIR"] = f"/run/user/{p.pw_uid}"
                            out_m = _sp.check_output(
                                ["su", "-s", "/bin/sh", p.pw_name, "-c",
                                 f"DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/{p.pw_uid}/bus playerctl metadata --format '{ { title} } |{ { artist} } |{ { position} } '"],
                                stderr=_sp.DEVNULL, timeout=0.25
                            ).decode("utf-8", "ignore").strip()
                            if out_m and "|" in out_m:
                                parts = out_m.split("|")
                                title_s = parts[0].strip()
                                artist_s = parts[1].strip() if len(parts) > 1 else ""
                                pos_s = parts[2].strip() if len(parts) > 2 else ""
                                if title_s:
                                    found_t = f"{title_s} - {artist_s}" if artist_s else title_s
                                if pos_s.isdigit():
                                    st["cas_sec"] = int(pos_s) / 1_000_000.0
                                break
                except Exception:
                    pass
                if found_t:
                    st["cas_trk_txt"] = found_t.upper()
                elif "cas_trk_txt" not in st:
                    st["cas_trk_txt"] = "STEREO TAPE DECK"
            trk = st.get("cas_trk_txt", "STEREO TAPE DECK")
            FONT3X5 = {
                'A':(2,5,7,5,5),'B':(6,5,6,5,6),'C':(3,4,4,4,3),'D':(6,5,5,5,6),'E':(7,4,6,4,7),
                'F':(7,4,6,4,4),'G':(3,4,5,5,3),'H':(5,5,7,5,5),'I':(7,2,2,2,7),'J':(1,1,1,5,2),
                'K':(5,5,6,5,5),'L':(4,4,4,4,7),'M':(5,7,5,5,5),'N':(5,7,7,5,5),'O':(2,5,5,5,2),
                'P':(6,5,6,4,4),'Q':(2,5,5,6,3),'R':(6,5,6,5,5),'S':(3,4,2,1,6),'T':(7,2,2,2,2),
                'U':(5,5,5,5,7),'V':(5,5,5,5,2),'W':(5,5,5,7,5),'X':(5,5,2,5,5),'Y':(5,5,2,2,2),
                'Z':(7,1,2,4,7),'0':(7,5,5,5,7),'1':(2,6,2,2,7),'2':(6,1,2,4,7),'3':(6,1,6,1,6),
                '4':(5,5,7,1,1),'5':(7,4,6,1,6),'6':(3,4,6,5,2),'7':(7,1,2,4,4),'8':(7,5,7,5,7),
                '9':(7,5,7,1,6),'-':(0,0,7,0,0),':':(0,2,0,2,0),'.':(0,0,0,0,2),'•':(0,2,7,2,0),
                ' ':(0,0,0,0,0),'А':(2,5,7,5,5),'Б':(7,4,6,5,6),'В':(6,5,6,5,6),'Г':(7,4,4,4,4),
                'Д':(3,5,5,7,5),'Е':(7,4,6,4,7),'Ж':(5,7,2,7,5),'З':(6,1,2,1,6),'И':(5,5,7,5,5),
                'Й':(2,5,7,5,5),'К':(5,5,6,5,5),'Л':(3,5,5,5,5),'М':(5,7,5,5,5),'Н':(5,5,7,5,5),
                'О':(2,5,5,5,2),'П':(7,5,5,5,5),'Р':(6,5,6,4,4),'С':(3,4,4,4,3),'Т':(7,2,2,2,2),
                'У':(5,5,3,1,6),'Ф':(2,7,7,2,2),'Х':(5,5,2,5,5),'Ц':(5,5,5,7,1),'Ч':(5,5,7,1,1),
                'Ш':(5,5,5,5,7),'Щ':(5,5,5,7,1),'Ы':(4,4,6,5,6),'Ь':(4,4,6,5,6),'Э':(6,1,3,1,6),
                'Ю':(5,7,7,7,5),'Я':(3,5,3,5,5)
            }
            def draw_txt_line(y_st, x_top, y_lim, text_s, col):
                cy_t = y_st
                for ch in text_s:
                    if cy_t + 3 > y_lim:
                        break
                    gl = FONT3X5.get(ch, FONT3X5[' '])
                    for r_i, row_bits in enumerate(gl):
                        px_r = x_top - r_i
                        if ly0 < px_r < ly1:
                            for c_i in range(3):
                                if (row_bits >> (2 - c_i)) & 1:
                                    rgb[cy_t + c_i, px_r] = col
                    cy_t += 4
            txt_lim = lx1 - 26
            max_chars = max(6, (txt_lim - (lx0 + 3)) // 4)
            line1 = trk[:max_chars]
            line2 = trk[max_chars:max_chars * 2]
            draw_txt_line(lx0 + 3, ly1 - 4, txt_lim, line1, amb_hi)
            if line2:
                draw_txt_line(lx0 + 3, ly1 - 11, txt_lim, line2, amb_main)
            sec_tot = int(st.get("cas_sec", 0))
            t_str = f"{(sec_tot // 60) % 100:02d}:{sec_tot % 60:02d}"
            draw_txt_line(lx1 - 22, ly1 - 4, lx1 - 2, t_str, amb_hi)
            p_c = amb_hi if is_play else amb_dim
            for k in range(5):
                rgb[lx1 - 21 + k, ly0 + 4 + k // 2:ly0 + 8 - k // 2] = p_c
            rgb[lx1 - 14:lx1 - 4, ly0 + 5:ly0 + 7] = amb_main if is_play else amb_dim
        cy0, cy1 = s_left_end + 4, s_right_start - 3
        cx0, cx1 = 2, gh - 3
        if cy1 - cy0 > 44 and cx1 - cx0 > 12:
            rgb[cy0:cy1, cx0:cx1] = c_shell
            rgb[cy0:cy1, cx0] = rgb[cy0:cy1, cx1 - 1] = c_edge
            rgb[cy0, cx0:cx1] = rgb[cy1 - 1, cx0:cx1] = c_edge
            for sy in (cy0 + 2, cy1 - 3):
                for sx in (cx0 + 2, cx1 - 3):
                    rgb[sy, sx] = c_edge
            lbl_x0 = max(cx0 + 2, cx1 - 6)
            rgb[cy0 + 4:cy1 - 4, lbl_x0:cx1 - 2] = amb_main
            rgb[cy0 + 4:cy1 - 4, lbl_x0] = amb_hi
            wy0 = cy0 + int((cy1 - cy0) * 0.15)
            wy1 = cy1 - int((cy1 - cy0) * 0.15)
            wx0 = cx0 + 4
            wx1 = max(wx0 + 6, lbl_x0 - 2)
            rgb[wy0:wy1, wx0:wx1] = c_dark
            rgb[wy0:wy1, wx0] = rgb[wy0:wy1, wx1 - 1] = c_edge * 0.85
            rgb[wy0, wx0:wx1] = rgb[wy1 - 1, wx0:wx1] = c_edge * 0.85
            tape_x = cx0 + 2
            rgb[cy0 + 5:cy1 - 5, tape_x] = tape_col
            off_t = int(ang_r * 8.0)
            for ty in range(cy0 + 5, cy1 - 5):
                if (ty + off_t) % 5 == 0:
                    rgb[ty, tape_x] = amb_main * 0.85
            for ry_g in (cy0 + 5, cy1 - 6):
                rgb[ry_g - 1:ry_g + 2, tape_x:tape_x + 2] = c_edge
            reel_cx = (wx0 + wx1) // 2
            reel_y1 = wy0 + int((wy1 - wy0) * 0.27)
            reel_y2 = wy0 + int((wy1 - wy0) * 0.73)
            prog = 0.5 + 0.35 * np.sin(st.get("cas_sec", 0.0) * 0.15)
            max_r = max(5, (wx1 - wx0) // 2 - 1)
            r_outer1 = min(max_r, int(max_r * (0.68 + 0.32 * prog)))
            r_outer2 = min(max_r, int(max_r * (0.68 + 0.32 * (1.0 - prog))))
            r_hub = max(3, max_r // 2)
            for r_cy, r_out in ((reel_y1, r_outer1), (reel_y2, r_outer2)):
                for dy in range(-r_out, r_out + 1):
                    for dx in range(-r_out, r_out + 1):
                        d2 = dy * dy + dx * dx
                        if r_hub * r_hub < d2 <= r_out * r_out:
                            py, px = r_cy + dy, reel_cx + dx
                            if wy0 < py < wy1 and wx0 < px < wx1:
                                ring = 1.2 if (int(np.sqrt(d2)) % 2 == 0) else 0.85
                                rgb[py, px] = tape_col * ring
                        elif d2 <= r_hub * r_hub:
                            py, px = r_cy + dy, reel_cx + dx
                            if wy0 < py < wy1 and wx0 < px < wx1:
                                rgb[py, px] = amb_hi if d2 >= (r_hub - 1) ** 2 else c_dark
                for ti in range(6):
                    ta = ang_r + ti * (np.pi / 3.0)
                    for rf in np.linspace(1.2, r_hub - 0.5, 4):
                        ty = int(round(r_cy + np.cos(ta) * rf))
                        tx = int(round(reel_cx + np.sin(ta) * rf))
                        if wy0 < ty < wy1 and wx0 < tx < wx1:
                            rgb[ty, tx] = [1.0, 0.92, 0.70]
        ry0, ry1 = s_right_start + 4, gw - 3
        r_mid = ry0 + int((ry1 - ry0) * 0.48)
        if r_mid - ry0 > 20 and gh > 12:
            rgb[ry0:r_mid, 3:gh - 3] = amb_bg
            rgb[ry0:r_mid, 3] = rgb[ry0:r_mid, gh - 4] = amb_main * 0.8
            rgb[ry0, 3:gh - 3] = rgb[r_mid - 1, 3:gh - 3] = amb_main * 0.8
            n_b = max(6, (r_mid - ry0 - 6) // 4)
            for bi in range(n_b):
                by = ry0 + 3 + bi * 4
                b_idx = min(len(vals) - 1, int((bi / float(n_b)) * len(vals)))
                bh_v = int((float(vals[b_idx]) / 255.0) * br * max(3, gh - 9))
                for bx in range(4, 4 + bh_v, 2):
                    if bx < gh - 4:
                        rgb[by:by + 2, bx] = amb_hi if bx > gh - 8 else amb_main
        dy0, dy1 = r_mid + 3, ry1
        if dy1 - dy0 > 18 and gh > 12:
            rgb[dy0:dy1, 3:gh - 3] = c_panel
            rgb[dy0:dy1, 3] = rgb[dy0:dy1, gh - 4] = c_edge * 0.65
            rgb[dy0, 3:gh - 3] = rgb[dy1 - 1, 3:gh - 3] = c_edge * 0.65
            for vy in (dy0 + 2, dy1 - 3):
                for vx in (5, gh - 6):
                    rgb[vy, vx] = c_edge
            btn_end = dy0 + (dy1 - dy0) // 2
            for b_y in range(dy0 + 5, btn_end - 2, 7):
                rgb[b_y:b_y + 4, 6:gh - 7] = c_shell
                rgb[b_y + 1:b_y + 3, gh - 10:gh - 8] = amb_main
            for gy_s in range(btn_end + 2, dy1 - 4, 4):
                rgb[gy_s, 6:gh - 7] = c_dark
                rgb[gy_s + 1, 6:gh - 7] = c_edge * 0.45
        cmode = cfg.get("oel_color_mode", "orig")
        if cmode != "orig":
            lum = np.mean(rgb, axis=2, keepdims=True)
            if cmode == "wallpaper": cr, cg, cb = r_m / 255.0, g_m / 255.0, b_m / 255.0
            else:
                hx = cfg.get("oel_custom_color", "#ff9a14").lstrip("#")
                cr, cg, cb = int(hx[0:2], 16) / 255.0, int(hx[2:4], 16) / 255.0, int(hx[4:6], 16) / 255.0
            rgb = lum * np.array([cr, cg, cb], dtype=np.float32)
        u32 = ((np.clip(rgb[:, :, 0] * 255, 0, 255).astype(np.uint32) << 16) | (np.clip(rgb[:, :, 1] * 255, 0, 255).astype(np.uint32) << 8) | np.clip(rgb[:, :, 2] * 255, 0, 255).astype(np.uint32))
        up = np.repeat(np.repeat(u32, px_sz, axis=0), px_sz, axis=1)
        uh, uw = min(vis_H, up.shape[0]), min(W, up.shape[1])
        fb[:uh, :uw] = up[:uh, :uw]
        return
    if sc == "oel_300zx":
        import time as _tm
        rgb = np.zeros((gw, gh, 3), dtype=np.float32)
        vfd_g = np.array([0.08, 1.0, 0.42], dtype=np.float32)
        vfd_hi = np.array([0.40, 1.0, 0.70], dtype=np.float32)
        vfd_mid = np.array([0.04, 0.55, 0.22], dtype=np.float32)
        vfd_dim = np.array([0.02, 0.22, 0.09], dtype=np.float32)
        vfd_bg = np.array([0.01, 0.07, 0.03], dtype=np.float32)
        vfd_amb = np.array([1.0, 0.65, 0.10], dtype=np.float32)
        vfd_red = np.array([1.0, 0.22, 0.15], dtype=np.float32)
        rgb[:, :] = vfd_bg
        rgb[::2, 1:gh - 1:2] = vfd_bg * 1.8
        rgb[:, 0] = vfd_g * 0.75; rgb[:, gh - 1] = vfd_g * 0.75
        rgb[0, :] = vfd_g * 0.75; rgb[gw - 1, :] = vfd_g * 0.75
        s1, s2, s3 = int(gw * 0.14), int(gw * 0.61), int(gw * 0.85)
        for sep in (s1, s2, s3):
            if 0 <= sep < gw:
                rgb[sep, 1:gh - 1] = vfd_g * 0.9
                if sep + 1 < gw: rgb[sep + 1, 1:gh - 1] = vfd_dim
        w_col = max(3, (s1 - 6) // 3)
        lvls = [
            int(2 + (bass * 0.7 + mid * 0.3) * br * (gh - 5)),
            int(2 + bass * br * (gh - 5)),
            int(2 + (mid * 0.6 + high * 0.4) * br * (gh - 5))
        ]
        for ci in range(3):
            cy0 = 3 + ci * (w_col + 1)
            cy1 = min(s1 - 2, cy0 + w_col)
            if cy1 > cy0:
                for x in range(2, gh - 2, 2):
                    if ci == 0:
                        col = vfd_red if x <= 3 else (vfd_amb if x >= gh - 4 else vfd_g)
                    elif ci == 1:
                        col = vfd_red if x >= gh - 4 else (vfd_amb if x >= gh - 6 else vfd_g)
                    else:
                        col = vfd_red if x <= 3 else vfd_g
                    rgb[cy0:cy1, x] = col if x <= lvls[ci] else vfd_dim
        y_s, y_e = s1 + 3, s2 - 3
        span_y = max(1, y_e - y_s)
        spd_val = int(min(288, (bass * 0.68 + mid * 0.32) * br * 240))
        DIGITS = {
            0: (1,1,1,1,1,1,0), 1: (0,1,1,0,0,0,0), 2: (1,1,0,1,1,0,1), 3: (1,1,1,1,0,0,1),
            4: (0,1,1,0,0,1,1), 5: (1,0,1,1,0,1,1), 6: (1,0,1,1,1,1,1), 7: (1,1,1,0,0,0,0),
            8: (1,1,1,1,1,1,1), 9: (1,1,1,1,0,1,1)
        }
        def draw_7seg(y0, x0, d, col):
            seg = DIGITS.get(d, DIGITS[0])
            if seg[0] and x0 + 6 < gh: rgb[y0:y0+4, x0+6] = col
            if seg[1] and y0 + 3 < gw: rgb[y0+3, x0+3:x0+7] = col
            if seg[2] and y0 + 3 < gw: rgb[y0+3, x0:x0+4] = col
            if seg[3]: rgb[y0:y0+4, x0] = col
            if seg[4]: rgb[y0, x0:x0+4] = col
            if seg[5]: rgb[y0, x0+3:x0+7] = col
            if seg[6] and x0 + 3 < gh: rgb[y0:y0+4, x0+3] = col
        if gh > 8 and y_s + 5 < y_e:
            blink = (int(now_m * 3.5) % 2 == 0) and (bass * br > 0.38)
            t_col = vfd_hi if blink else vfd_dim
            rgb[y_s + 1, gh - 5] = t_col
            rgb[y_s + 2, gh - 6:gh - 3] = t_col
            rgb[y_s + 3, gh - 7:gh - 2] = t_col
        sp_y0 = y_s + 6
        sp_w = 24
        if sp_y0 + sp_w < y_e and gh > 11:
            rgb[sp_y0:sp_y0+sp_w, gh-10:gh-2] = vfd_bg * 0.3
            rgb[sp_y0:sp_y0+sp_w, gh-10] = vfd_g * 0.85; rgb[sp_y0:sp_y0+sp_w, gh-2] = vfd_g * 0.85
            rgb[sp_y0, gh-10:gh-1] = vfd_g * 0.85; rgb[sp_y0+sp_w-1, gh-10:gh-1] = vfd_g * 0.85
            d1, d2, d3 = (spd_val // 100) % 10, (spd_val // 10) % 10, spd_val % 10
            if d1 > 0: draw_7seg(sp_y0 + 2, gh - 9, d1, vfd_hi)
            draw_7seg(sp_y0 + 8, gh - 9, d2, vfd_hi)
            draw_7seg(sp_y0 + 14, gh - 9, d3, vfd_hi)
            rgb[sp_y0 + 20:sp_y0 + 22, gh - 4] = vfd_amb
        bx0 = sp_y0 + sp_w + 3
        if bx0 + 32 < y_e and gh > 10:
            for gi in range(6):
                gy = bx0 + gi * 4
                is_active = (gi == 3) or (gi == 4 and bass * br > 0.65)
                rgb[gy:gy+3, gh-5:gh-3] = vfd_hi if is_active else vfd_dim
            t_len = int(min(22, (bass * 0.5 + high * 0.5) * br * 22))
            rgb[bx0:bx0+22, gh-8:gh-6] = vfd_dim
            if t_len > 0:
                rgb[bx0:bx0+t_len, gh-8:gh-6] = vfd_amb if t_len > 15 else vfd_g
        if gh > 8 and y_e - 5 > bx0:
            blink_r = (int(now_m * 3.5) % 2 == 1) and (high * br > 0.35)
            tr_col = vfd_hi if blink_r else vfd_dim
            rgb[y_e - 2, gh - 5] = tr_col
            rgb[y_e - 3, gh - 6:gh - 3] = tr_col
            rgb[y_e - 4, gh - 7:gh - 2] = tr_col
        rgb[y_s:y_e, 2] = vfd_g * 0.85
        for i in range(span_y):
            frac = i / float(span_y)
            b_idx = min(len(vals) - 1, int(frac * len(vals)))
            v_norm = float(vals[b_idx]) / 255.0
            curve_h = int((frac ** 1.30) * (gh - 5) * (0.28 + 0.88 * v_norm))
            yy = y_s + i
            if i % 8 == 0 and i > 0:
                rgb[yy, 1:4] = vfd_hi
            if i % 2 == 0:
                top_x = min(gh - 2, 3 + curve_h)
                rgb[yy, 3:top_x] = vfd_g
                if top_x > 4:
                    rgb[yy, top_x - 1] = vfd_hi
                if curve_h > int((gh - 5) * 0.72):
                    rgb[yy, max(3, top_x - 2):top_x] = vfd_amb
                if curve_h > int((gh - 5) * 0.88):
                    rgb[yy, top_x - 1] = vfd_red
        d_s, d_e = s2 + 2, s3 - 2
        if d_e - d_s > 20 and gh > 10:
            cy_m, cx_m = (d_s + d_e) * 0.5, gh * 0.45
            for gy_p in range(d_s + 4, d_e - 3, 8):
                rgb[gy_p, 2] = vfd_dim
            verts = np.array([
                [-1.06, -0.40, -0.38], [-1.06, -0.40,  0.38],
                [-1.08, -0.18, -0.46], [-1.08, -0.18,  0.46],
                [-0.98, -0.02, -0.48], [-0.98, -0.02,  0.48],
                [-0.65,  0.06, -0.51], [-0.65,  0.06,  0.51],
                [-0.34,  0.14, -0.52], [-0.34,  0.14,  0.52],
                [-0.06,  0.64, -0.40], [-0.06,  0.64,  0.40],
                [ 0.44,  0.62, -0.40], [ 0.44,  0.62,  0.40],
                [ 0.78,  0.26, -0.49], [ 0.78,  0.26,  0.49],
                [ 0.98,  0.18, -0.48], [ 0.98,  0.18,  0.48],
                [ 1.04, -0.16, -0.48], [ 1.04, -0.16,  0.48],
                [ 1.00, -0.40, -0.45], [ 1.00, -0.40,  0.45],
                [-0.62, -0.40, -0.50], [-0.62, -0.40,  0.50],
                [ 0.62, -0.40, -0.50], [ 0.62, -0.40,  0.50],
                [-0.85,  0.04, -0.17], [-0.85,  0.04,  0.17],
                [-0.42,  0.12, -0.21], [-0.42,  0.12,  0.21],
                [ 0.19,  0.64, -0.06], [ 0.19,  0.64,  0.06],
            ], dtype=np.float32)
            edges = [
                (0,1), (2,3), (4,5), (6,7), (8,9), (10,11), (12,13), (14,15), (16,17), (18,19), (20,21),
                (0,2), (2,4), (4,6), (6,8), (8,10), (10,12), (12,14), (14,16), (16,18), (18,20),
                (1,3), (3,5), (5,7), (7,9), (9,11), (11,13), (13,15), (15,17), (17,19), (19,21),
                (0,22), (22,24), (24,20), (1,23), (23,25), (25,21),
                (6,22), (8,22), (14,24), (16,24), (7,23), (9,23), (15,25), (17,25),
                (26,27), (27,29), (29,28), (28,26), (10,30), (12,30), (11,31), (13,31), (30,31),
                (8,12), (9,13), (10,14), (11,15)
            ]
            ang_car = ph * 1.35 + bass * br * 0.25
            ca, sa = np.cos(ang_car), np.sin(ang_car)
            pitch = 0.22
            cp, sp = np.cos(pitch), np.sin(pitch)
            scale_y = min((d_e - d_s) * 0.30, gh * 1.45)
            scale_x = (gh - 4) * 0.85
            pts_2d = []
            for vx, vy, vz in verts:
                rx = vx * ca - vz * sa
                rz = vx * sa + vz * ca
                ry = vy * cp - rz * sp
                dz = vy * sp + rz * cp + 3.4
                persp = 3.0 / max(1.4, dz)
                py = cy_m + rx * scale_y * persp
                px = cx_m + ry * scale_x * persp
                pts_2d.append((py, px, dz))
            def draw_aa_line(p0, p1, base_col):
                y0, x0, z0 = p0; y1, x1, z1 = p1
                z_avg = (z0 + z1) * 0.5
                shade = float(np.clip(1.35 - (z_avg - 2.4) * 0.42, 0.32, 1.05))
                col = base_col * shade
                steps = max(int(max(abs(y1 - y0), abs(x1 - x0)) * 1.1), 2)
                for st_i in range(steps + 1):
                    t = st_i / float(steps)
                    fy = y0 + (y1 - y0) * t
                    fx = x0 + (x1 - x0) * t
                    iy, ix = int(fy), int(fx)
                    wy, wx = fy - iy, fx - ix
                    if d_s <= iy <= d_e and 1 <= ix < gh - 1:
                        rgb[iy, ix] = np.maximum(rgb[iy, ix], col)
            for idx_e, (i0, i1) in enumerate(edges):
                c_line = vfd_hi if idx_e in (2, 4, 5, 6, 8, 9) else vfd_g
                draw_aa_line(pts_2d[i0], pts_2d[i1], c_line)
            wheels = [(-0.62, -0.36, -0.50), (-0.62, -0.36, 0.50), (0.62, -0.36, -0.50), (0.62, -0.36, 0.50)]
            for wx, wy, wz in wheels:
                rx = wx * ca - wz * sa
                rz = wx * sa + wz * ca
                ry = wy * cp - rz * sp
                dz = wy * sp + rz * cp + 3.4
                persp = 3.0 / max(1.4, dz)
                py_c = cy_m + rx * scale_y * persp
                px_c = cx_m + ry * scale_x * persp
                w_shade = float(np.clip(1.35 - (dz - 2.4) * 0.42, 0.35, 1.05))
                r_tire_y = 3.6 * abs(ca) + 1.4
                r_tire_x = 3.8
                for a_w in range(0, 360, 30):
                    ar = np.deg2rad(a_w)
                    wy_p = int(round(py_c + np.cos(ar) * r_tire_y))
                    wx_p = int(round(px_c + np.sin(ar) * r_tire_x))
                    if d_s <= wy_p <= d_e and 1 <= wx_p < gh - 1:
                        rgb[wy_p, wx_p] = np.maximum(rgb[wy_p, wx_p], vfd_hi * w_shade)
                    wy_in = int(round(py_c + np.cos(ar) * (r_tire_y * 0.55)))
                    wx_in = int(round(px_c + np.sin(ar) * (r_tire_x * 0.55)))
                    if d_s <= wy_in <= d_e and 1 <= wx_in < gh - 1:
                        rgb[wy_in, wx_in] = np.maximum(rgb[wy_in, wx_in], vfd_g * w_shade)
                iy_c, ix_c = int(round(py_c)), int(round(px_c))
                if d_s <= iy_c <= d_e and 1 <= ix_c < gh - 1:
                    rgb[iy_c, ix_c] = vfd_amb * w_shade
            if bass * br > 0.35:
                for hi_idx in (4, 5):
                    hy, hx_p, _ = pts_2d[hi_idx]
                    iy, ix = int(round(hy)), int(round(hx_p))
                    if d_s <= iy <= d_e and 1 <= ix < gh - 1:
                        rgb[iy, ix] = vfd_amb
        c_s, c_e = s3 + 3, gw - 3
        c_w = c_e - c_s
        if c_w >= 40 and gh >= 16:
            bx_y0, bx_y1 = c_s + 2, c_e - 2
            bx_x0, bx_x1 = 3, gh - 3
            rgb[bx_y0:bx_y1, bx_x0:bx_x1] = vfd_bg * 0.35
            rgb[bx_y0:bx_y1, bx_x0] = rgb[bx_y0:bx_y1, bx_x1 - 1] = vfd_g * 0.85
            rgb[bx_y0, bx_x0:bx_x1] = rgb[bx_y1 - 1, bx_x0:bx_x1] = vfd_g * 0.85
            lt = _tm.localtime()
            h1, h2 = lt.tm_hour // 10, lt.tm_hour % 10
            m1, m2 = lt.tm_min // 10, lt.tm_min % 10
            dw = max(8, (bx_y1 - bx_y0 - 16) // 4)
            dh = max(12, bx_x1 - bx_x0 - 6)
            xm = dh // 2
            def draw_big_digit(y0, x0, d, col):
                seg = DIGITS.get(d, DIGITS[0])
                if seg[0]: rgb[y0:y0+dw, x0+dh-2:x0+dh] = col
                if seg[1]: rgb[y0+dw-2:y0+dw, x0+xm:x0+dh] = col
                if seg[2]: rgb[y0+dw-2:y0+dw, x0:x0+xm+1] = col
                if seg[3]: rgb[y0:y0+dw, x0:x0+2] = col
                if seg[4]: rgb[y0:y0+2, x0:x0+xm+1] = col
                if seg[5]: rgb[y0:y0+2, x0+xm:x0+dh] = col
                if seg[6]: rgb[y0:y0+dw, x0+xm-1:x0+xm+1] = col
            tot_w = dw * 4 + 12
            cy_start = (bx_y0 + bx_y1 - tot_w) // 2
            cx_start = bx_x0 + 3
            draw_big_digit(cy_start, cx_start, h1, vfd_hi)
            draw_big_digit(cy_start + dw + 2, cx_start, h2, vfd_hi)
            col_y = cy_start + dw * 2 + 5
            if lt.tm_sec % 2 == 0:
                rgb[col_y:col_y+2, cx_start + xm // 2:cx_start + xm // 2 + 2] = vfd_amb
                rgb[col_y:col_y+2, cx_start + xm + xm // 2 - 1:cx_start + xm + xm // 2 + 1] = vfd_amb
            draw_big_digit(col_y + 5, cx_start, m1, vfd_hi)
            draw_big_digit(col_y + 5 + dw + 2, cx_start, m2, vfd_hi)
        t_mask = np.zeros((gw, gh), dtype=np.float32)
        overlay_oel_ticker(t_mask, now_m, cfg)
        if np.any(t_mask > 0.01):
            rgb[:, max(0, gh - 9):gh] *= 0.25
            rgb[t_mask > 0.5] = vfd_amb
        cmode = cfg.get("oel_color_mode", "orig")
        if cmode != "orig":
            lum = np.mean(rgb, axis=2, keepdims=True)
            if cmode == "wallpaper": cr, cg, cb = r_m / 255.0, g_m / 255.0, b_m / 255.0
            else:
                hx = cfg.get("oel_custom_color", "#14ff6a").lstrip("#")
                cr, cg, cb = int(hx[0:2], 16) / 255.0, int(hx[2:4], 16) / 255.0, int(hx[4:6], 16) / 255.0
            rgb = lum * np.array([cr, cg, cb], dtype=np.float32)
        u32 = ((np.clip(rgb[:, :, 0] * 255, 0, 255).astype(np.uint32) << 16) | (np.clip(rgb[:, :, 1] * 255, 0, 255).astype(np.uint32) << 8) | np.clip(rgb[:, :, 2] * 255, 0, 255).astype(np.uint32))
        up = np.repeat(np.repeat(u32, px_sz, axis=0), px_sz, axis=1)
        uh, uw = min(vis_H, up.shape[0]), min(W, up.shape[1])
        fb[:uh, :uw] = up[:uh, :uw]
        return
    if sc == "oel_hotline":
        rgb = np.zeros((gw, gh, 3), dtype=np.float32)
        wh = int(gh * 0.24)
        sky_k = ("hm_sky", gw, gh, wh)
        if sky_k not in st:
            sk = np.zeros((gh, 3), dtype=np.float32)
            for x in range(wh, gh):
                f = (x - wh) / max(1.0, gh - 1.0 - wh)
                if f < 0.45:
                    k = f / 0.45
                    sk[x] = [1.0 * (1 - k) + 0.96 * k, 0.42 * (1 - k) + 0.10 * k, 0.12 * (1 - k) + 0.52 * k]
                else:
                    k = (f - 0.45) / 0.55
                    sk[x] = [0.96 * (1 - k) + 0.16 * k, 0.10 * (1 - k) + 0.02 * k, 0.52 * (1 - k) + 0.30 * k]
            st[sky_k] = sk
        rgb[:, wh:gh] = st[sky_k][wh:gh]
        dt_hm = min(0.1, max(0.0, now_m - st.get("hm_last_t", now_m)))
        st["hm_last_t"] = now_m
        snd_boost = 0.45 + (bass * 1.45 + mid * 0.85) * br
        st["hm_scroll"] = st.get("hm_scroll", 0.0) + dt_hm * snd_boost * float(cfg.get("oel_speed", 1.0))
        hm_ph = st["hm_scroll"]
        rgb[:, :wh] = [0.07, 0.01, 0.10]
        rgb[:, wh] = [1.0, 0.22, 0.68]
        road_mid = max(2, wh // 2)
        off_r = int(hm_ph * 95.0)
        for ry in range(0, gw, 14):
            dash_y = (ry - (off_r % 14))
            if 0 <= dash_y < gw:
                rgb[dash_y:min(gw, dash_y + 7), road_mid] = [1.0, 0.72, 0.18]
        off_b = int(hm_ph * 22.0)
        ib, cy = off_b // 16, -(off_b % 16)
        while cy < gw:
            bi = ib % 60
            bw = int(st["bld_w"][bi])
            bh = min(gh - wh - 2, max(4, int(st["bld_h"][bi] * 0.85 + bass * br * 2.5)))
            y0, y1 = max(0, cy), min(gw, cy + bw - 1)
            if y1 > y0 and bh > 2:
                rgb[y0:y1, wh + 1:wh + 1 + bh] = [0.16, 0.02, 0.14]
                neon = [1.0, 0.18, 0.65] if (bi % 2 == 0) else [1.0, 0.68, 0.14]
                rgb[y0:y1, wh + bh] = neon
                for wy in range(max(y0, cy + 2), y1 - 1, 2):
                    for wx in range(wh + 2, wh + bh - 1, 2):
                        if st["win_mask"][bi, (wx - wh) % 16, (wy - cy) % 22]:
                            rgb[wy, wx] = neon
            cy += bw + 1
            ib += 1
        off_p = int(hm_ph * 58.0)
        py = -(off_p % 58)
        dark = [0.03, 0.0, 0.05]
        while py < gw + 14:
            ph_h = min(gh - 2, wh + int((gh - wh) * 0.84))
            for x_st in range(wh, ph_h + 1):
                bend = int((x_st - wh) * 0.12)
                y_tr = py + bend
                for dy in (-1, 0, 1) if x_st < wh + 4 else (0, 1):
                    if 0 <= y_tr + dy < gw:
                        rgb[y_tr + dy, x_st] = dark
            cy_top = py + int((ph_h - wh) * 0.12)
            for dy in (-1, 0, 1, 2):
                for dx in (-1, 0):
                    if 0 <= cy_top + dy < gw and wh <= ph_h + dx < gh:
                        rgb[cy_top + dy, ph_h + dx] = dark
            for side in (-1, 1):
                for span in range(1, 10):
                    ly = cy_top + side * span
                    lx = ph_h + (1 if span <= 3 else (0 if span <= 5 else -(span - 5) // 2))
                    if 0 <= ly < gw and wh <= lx < gh:
                        rgb[ly, lx] = dark
                        if lx - 1 >= wh:
                            rgb[ly, lx - 1] = dark
            py += 58
        car_y = int(gw * 0.22 + np.sin(now_m * 2.2) * 6.0)
        bounce = 1 if (bass * br > 0.55 and int(now_m * 14) % 2 == 0) else 0
        cx0 = 2 + bounce
        c_len = 26
        if car_y + c_len + 10 < gw and cx0 + 7 < gh:
            rgb[car_y - 2:car_y + c_len + 2, max(0, cx0 - 1)] = [1.0, 0.14, 0.72]
            c_body = [0.95, 0.94, 0.98]
            c_shade = [0.70, 0.65, 0.82]
            c_glass = [0.12, 0.88, 0.95]
            rgb[car_y:car_y + c_len, cx0 + 1:cx0 + 4] = c_body
            rgb[car_y + 1:car_y + c_len - 1, cx0 + 1] = c_shade
            rgb[car_y + 5:car_y + 17, cx0 + 4:cx0 + 6] = c_body
            rgb[car_y + 6:car_y + 10, cx0 + 4:cx0 + 6] = c_glass
            rgb[car_y + 13:car_y + 18, cx0 + 4:cx0 + 6] = c_glass
            rgb[car_y:car_y + 3, cx0 + 4:cx0 + 6] = [1.0, 0.18, 0.65]
            for wy_c in (car_y + 5, car_y + c_len - 6):
                rgb[wy_c - 2:wy_c + 3, cx0:cx0 + 3] = [0.04, 0.02, 0.06]
                rgb[wy_c - 1:wy_c + 2, cx0 + 1] = [0.85, 0.95, 1.0]
            rgb[car_y - 1:car_y + 1, cx0 + 2:cx0 + 4] = [1.0, 0.12, 0.18]
            trail_l = int(6 + (bass + mid) * br * 16)
            for ti in range(1, trail_l):
                if car_y - ti >= 0:
                    fade = max(0.0, 1.0 - ti / float(trail_l))
                    rgb[car_y - ti, cx0 + 1] = np.maximum(rgb[car_y - ti, cx0 + 1], [1.0 * fade, 0.16 * fade, 0.68 * fade])
            beam_l = int(12 + bass * br * 14)
            for bi_x in range(beam_l):
                by = car_y + c_len + bi_x
                if by < gw:
                    fade = max(0.0, 1.0 - bi_x / float(beam_l))
                    spread = 1 + bi_x // 7
                    for bx in range(max(0, cx0 + 1 - spread // 2), min(wh + 1, cx0 + 3 + spread)):
                        rgb[by, bx] = np.maximum(rgb[by, bx], [1.0 * fade * 0.85, 0.92 * fade * 0.85, 0.45 * fade * 0.85])
        t_mask = np.zeros((gw, gh), dtype=np.float32)
        overlay_oel_ticker(t_mask, now_m, cfg)
        if np.any(t_mask > 0.01):
            rgb[:, max(0, gh - 9):gh] *= 0.25
            rgb[t_mask > 0.5] = [1.0, 0.85, 0.20]
        cmode = cfg.get("oel_color_mode", "orig")
        if cmode != "orig":
            lum = np.mean(rgb, axis=2, keepdims=True)
            if cmode == "wallpaper": cr, cg, cb = r_m / 255.0, g_m / 255.0, b_m / 255.0
            else:
                hx = cfg.get("oel_custom_color", "#ff2d9b").lstrip("#")
                cr, cg, cb = int(hx[0:2], 16) / 255.0, int(hx[2:4], 16) / 255.0, int(hx[4:6], 16) / 255.0
            rgb = lum * np.array([cr, cg, cb], dtype=np.float32)
        u32 = ((np.clip(rgb[:, :, 0] * 255, 0, 255).astype(np.uint32) << 16) | (np.clip(rgb[:, :, 1] * 255, 0, 255).astype(np.uint32) << 8) | np.clip(rgb[:, :, 2] * 255, 0, 255).astype(np.uint32))
        up = np.repeat(np.repeat(u32, px_sz, axis=0), px_sz, axis=1)
        uh, uw = min(vis_H, up.shape[0]), min(W, up.shape[1])
        fb[:uh, :uw] = up[:uh, :uw]
        return
    if sc == "oel_dolphins":
        hor = int(gh * 0.48)
        for r in range(hor):
            d = 1.0 - (r / max(1, hor)); amp = (0.8 + d * 2.3) * (1.0 + bass * br * 0.6)
            cr = np.sin(np.arange(gw) * (0.045 + d * 0.05) + ph * (2.2 + d * 2.8) + r * 0.55) * amp
            grid[:, r] = np.clip(0.22 + 0.58 * np.clip(cr / max(1.0, amp), 0, 1) * (0.45 + 0.55 * (1 - d)) + ((np.arange(gw) + r) % 2 == 0) * 0.14, 0, 0.85)
        grid[:, hor] = 0.75
        for di in range(2):
            cyc = (ph * 0.42 + di * 0.5) % 1.0; dyc, dxc = int(gw * (0.14 + 0.72 * cyc)), hor + np.sin(cyc * np.pi) * (gh * (0.44 + bass * br * 0.14)) - gh * 0.10; pit = np.cos(cyc * np.pi) * 0.85
            if dxc > 1:
                for bt in np.linspace(-1.0, 1.0, 24):
                    bx = bt * 14.0; th = (1.0 - bt ** 2) * 3.2 + (2.2 if -0.15 < bt < 0.15 else 0.0)
                    if bt < -0.78: th = abs(bt + 0.78) * 14.0
                    ry, rx = int(dyc + bx * np.cos(pit)), int(dxc + bx * np.sin(pit))
                    for ox in range(-max(1, int(th)) // 2, max(1, int(th)) + 1):
                        if 0 <= ry < gw and 0 <= rx + ox < gh: grid[ry, rx + ox] = 1.0
    elif sc == "oel_highway":
        hor = int(gh * 0.52); mtn = (np.sin(np.arange(gw) * 0.03 + ph * 0.15) * 0.5 + np.cos(np.arange(gw) * 0.075 - ph * 0.08) * 0.5 + 1.0) * (gh * 0.18)
        for yi in range(gw):
            mh = int(mtn[yi])
            if mh > 0: grid[yi, hor:min(gh, hor + mh)] = 0.28
        vp = gw * 0.5 + np.sin(ph * 0.35) * (gw * 0.14)
        for r in range(hor):
            t = 1.0 - (r / max(1, hor)); hw, yc = 4.0 + t * (gw * 0.34), vp + np.sin(ph * 0.35) * (1.0 - t) * 18.0
            for yy in (int(yc - hw), int(yc + hw)):
                if 0 <= yy < gw: grid[yy, r] = 0.95
            if ((t * 14.0 - ph * 5.5) % 1.0) < 0.48 and 0 <= int(yc) < gw: grid[int(yc), r] = 0.9
    elif sc == "oel_starfield":
        stars = st["stars"]; stars[:, 2] -= dt * spd * (0.45 + bass * br * 1.45); rst = stars[:, 2] <= 0.03
        if np.any(rst):
            rng = np.random.default_rng(); stars[rst, 0], stars[rst, 1], stars[rst, 2] = rng.uniform(-1.0, 1.0, int(np.sum(rst))), rng.uniform(-1.0, 1.0, int(np.sum(rst))), 1.0
        for sxn, syn, sz in stars:
            px, py = int(gw * 0.5 + (sxn / sz) * gw * 0.46), int(gh * 0.5 + (syn / sz) * gh * 0.46)
            if 0 <= px < gw and 0 <= py < gh: grid[px, py] = max(grid[px, py], float(np.clip(1.15 - sz, 0.25, 1.0)))
    elif sc == "oel_city":
        wh = int(gh * 0.26); grid[:, wh] = 0.65; cy, ib, off = 0, 0, int(ph * 3.0)
        while cy < gw:
            bi = (ib + off // 16) % 60; bw, bh = int(st["bld_w"][bi]), min(gh - wh - 2, int(st["bld_h"][bi] + bass * br * 3.0)); y0, y1 = cy, min(gw, cy + bw - 1)
            if y1 > y0 and bh > 2:
                grid[y0:y1, wh + 1:wh + 1 + bh] = 0.22; grid[y0:y1, wh + bh] = 0.85
                for wy in range(y0 + 2, y1 - 1, 2):
                    for wx in range(wh + 2, wh + bh - 1, 2):
                        if st["win_mask"][bi, (wx - wh) % 16, (wy - y0) % 22]:
                            grid[wy, wx] = 0.92; rx = wh - 1 - (wx - wh) // 2
                            if 0 <= rx < wh: grid[wy, rx] = 0.45
            cy += bw + 1; ib += 1
    elif sc == "oel_f1":
        hor = int(gh * 0.55); grid[:, hor] = 0.7
        for r in range(hor):
            t = 1.0 - (r / max(1, hor)); hw, yc = 6.0 + t * (gw * 0.36), gw * 0.5 + np.sin(ph * 0.5) * (1.0 - t) * 22.0; curb = 0.95 if ((t * 18.0 - ph * 8.0) % 1.0) < 0.5 else 0.35
            for yy in (int(yc - hw), int(yc + hw)):
                if 0 <= yy < gw: grid[yy, r] = curb
        cy = int(gw * 0.5 + np.sin(ph * 0.5) * 10.0); grid[max(0, cy - 12):min(gw, cy + 13), 1:4] = 0.95; grid[max(0, cy - 6):min(gw, cy + 7), 4:9] = 0.85
    elif sc == "oel_heli":
        wh = int(gh * 0.25); grid[:, wh] = 0.6 + 0.2 * np.sin(np.arange(gw) * 0.2 + ph * 4.0); hy, hx = int(gw * 0.5 + np.sin(ph * 0.6) * (gw * 0.28)), int(gh * 0.62 + np.cos(ph * 1.3) * (gh * 0.14 + bass * br * 2.0))
        if 4 <= hx < gh - 4:
            grid[max(0, hy - 9):min(gw, hy + 10), hx - 2:hx + 3] = 0.95; grid[max(0, hy - 22):max(0, hy - 8), hx] = 0.85; rw = int(abs(np.sin(ph * 18.0)) * 24) + 4; grid[max(0, hy - rw):min(gw, hy + rw + 1), min(gh - 1, hx + 4)] = 1.0
    elif sc == "oel_train":
        fy = int(gw * 0.72)
        for dy in range(-45, 46):
            if 0 <= fy + dy < gw:
                fh = int((1.0 - abs(dy) / 46.0) * (gh * 0.65))
                if fh > 2: grid[fy + dy, 4:4 + fh] = 0.25 if fh < gh * 0.45 else 0.85
        grid[:, 3] = 0.8; ty = int((ph * 55.0) % (gw + 160)) - 140
        for s in range(4):
            ya, yb = max(0, ty + s * 34), min(gw, ty + s * 34 + 31)
            if yb > ya: grid[ya:yb, 4:10] = 0.95; grid[ya + 2:yb - 2:4, 6:8] = 0.25
    elif sc == "oel_aquarium":
        for fi in range(7):
            fy, fx = int(((fi * 53 + ph * (12.0 + (fi % 3) * 4.0)) % (gw + 20)) - 10), int(gh * (0.2 + (fi * 0.11) % 0.65) + np.sin(ph * 2.5 + fi) * 2.0)
            if 2 <= fx < gh - 2:
                for dy in range(-4, 5):
                    if 0 <= fy + dy < gw: grid[fy + dy, fx] = 0.95
        for bi in range(12):
            by, bx = int((bi * 37) % gw), int((ph * (8.0 + (bi % 4) * 2.0) + bi * 5) % gh)
            if 0 <= bx < gh: grid[by, bx] = 0.85
    elif sc == "oel_jet_hud":
        cy, cx, rl, pf = gw * 0.5, gh * 0.5, np.sin(ph * 0.65) * 0.35, np.cos(ph * 0.45) * (gh * 0.18)
        _oel_line(grid, cy - np.cos(rl) * gw * 0.35, cx + pf - np.sin(rl) * gw * 0.35, cy + np.cos(rl) * gw * 0.35, cx + pf + np.sin(rl) * gw * 0.35, 0.85); _oel_line(grid, cy - 8, cx, cy + 8, cx, 1.0); _oel_line(grid, cy, cx - 3, cy, cx + 3, 1.0)
    elif sc == "oel_sphere":
        cy, cx, ry, rx = gw * 0.5, gh * 0.5, min(gw * 0.28, gh * 1.6), gh * 0.44
        for lon in np.linspace(0, np.pi, 7, endpoint=False):
            a = lon + ph * 0.9; pts = [(cy + np.sin(lat) * np.sin(a) * ry, cx + np.cos(lat) * rx) for lat in np.linspace(0, np.pi, 18)]
            for i in range(len(pts) - 1): _oel_line(grid, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 0.85)
    elif sc == "oel_cube":
        cy, cx, a1, a2, verts = gw * 0.5, gh * 0.5, ph * 1.1, ph * 0.75, []
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    x, z = sx * np.cos(a1) - sz * np.sin(a1), sx * np.sin(a1) + sz * np.cos(a1); y, z = sy * np.cos(a2) - z * np.sin(a2), sy * np.sin(a2) + z * np.cos(a2); sf = (2.8 + bass * br * 0.7) / (3.6 + z); verts.append((cy + x * sf * gh * 0.55, cx + y * sf * gh * 0.42))
        for i, j in [(0,1),(0,2),(0,4),(1,3),(1,5),(2,3),(2,6),(3,7),(4,5),(4,6),(5,7),(6,7)]: _oel_line(grid, verts[i][0], verts[i][1], verts[j][0], verts[j][1], 0.95)
    elif sc == "oel_tunnel":
        cy, cx = gw * 0.5 + np.sin(ph * 0.4) * (gw * 0.12), gh * 0.5
        for k in range(7):
            z = ((k / 7.0 - (ph * 0.55) % (1.0 / 7.0)) % 1.0)
            if z < 0.05: continue
            hy, hx, bv = (gw * 0.48) * z, (gh * 0.48) * z, float(np.clip(z * 1.1, 0.25, 1.0))
            _oel_line(grid, cy - hy, cx - hx, cy + hy, cx - hx, bv); _oel_line(grid, cy - hy, cx + hx, cy + hy, cx + hx, bv); _oel_line(grid, cy - hy, cx - hx, cy - hy, cx + hx, bv); _oel_line(grid, cy + hy, cx - hx, cy + hy, cx + hx, bv)
    elif sc == "oel_terrain":
        for ri in range(6):
            d = (ri + (ph * 1.4) % 1.0) / 6.0; ys = np.arange(0, gw, 2); hts = gh * (0.15 + (1.0 - d) * 0.65) + (np.sin(ys * 0.06 + ri * 1.7 + ph * 0.8) + np.cos(ys * 0.13 - ri)) * (gh * 0.12 * (1.0 - d * 0.5))
            grid[ys, np.clip(hts.astype(np.int32), 0, gh-1)] = np.maximum(grid[ys, np.clip(hts.astype(np.int32), 0, gh-1)], float(np.clip(1.0 - d * 0.65, 0.3, 1.0)))
    elif sc == "oel_horses":
        grid[:, 1] = 0.75
        for hi in range(3):
            hy, hx = int(((ph * 24.0 + hi * 48) % (gw + 30)) - 15), int(3 + abs(np.sin(ph * 9.0 + hi * 1.5)) * 2.5)
            if 0 <= hy < gw and hx + 5 < gh: grid[max(0, hy - 5):min(gw, hy + 6), hx:hx + 3] = 0.95; grid[min(gw - 1, hy + 4):min(gw, hy + 7), hx + 3:hx + 6] = 0.95
    elif sc == "oel_shuttle":
        sy, sx = int(gw * 0.5), int(2 + (((ph * 0.25) % 1.0) ** 2) * (gh + 12))
        for dx in range(12):
            if 0 <= sx + dx < gh: wr = 3 if dx < 8 else max(1, (12 - dx)); grid[max(0, sy - wr):min(gw, sy + wr + 1), sx + dx] = 0.95
    elif sc == "oel_satellite":
        for yi in range(gw):
            c = int((1.0 - ((yi - gw * 0.5) / (gw * 0.5)) ** 2) * (gh * 0.28))
            if c > 0: grid[yi, :c] = 0.25; grid[yi, c] = 0.8
        sy, sx = int(gw * 0.5 + np.sin(ph * 0.45) * (gw * 0.34)), int(gh * 0.62 + np.cos(ph * 0.45) * (gh * 0.14))
        if 3 <= sx < gh - 3: grid[max(0, sy - 3):min(gw, sy + 4), sx - 2:sx + 3] = 0.95; grid[max(0, sy - 14):min(gw, sy + 15), sx] = 0.75
    elif sc == "oel_lightning":
        for bi in range(2):
            cx = int(gh * (0.28 + bi * 0.44))
            for y in range(0, gw, 3): cx = int(np.clip(cx + np.sin(y * 0.45 + ph * 18.0 + bi * 3.1) * (1.8 + bass * br * 2.5), 1, gh - 2)); grid[y:min(gw, y + 3), cx] = 1.0
    elif sc == "oel_atom":
        cy, cx = gw * 0.5, gh * 0.5; grid[max(0, int(cy)-3):min(gw, int(cy)+4), max(0, int(cx)-2):min(gh, int(cx)+3)] = 1.0
        for orb in range(3):
            ao = orb * (np.pi / 3.0); pts = [(cy + np.cos(t)*gw*0.34*np.cos(ao) - np.sin(t)*gh*0.38*np.sin(ao)*2.2, cx + np.cos(t)*gw*0.34*np.sin(ao)*0.28 + np.sin(t)*gh*0.38*np.cos(ao)) for t in np.linspace(0, 2*np.pi, 28)]
            for i in range(len(pts)-1): _oel_line(grid, pts[i][0], pts[i][1], pts[i+1][0], pts[i+1][1], 0.45)
    elif sc == "oel_sonar":
        cy, cx = gw * 0.5, gh * 0.5; _oel_line(grid, 0, cx, gw - 1, cx, 0.3); _oel_line(grid, cy, 0, cy, gh - 1, 0.3)
        for ri in range(4):
            rn = ((ph * 0.45 + ri * 0.25) % 1.0); pts = [(cy + np.cos(a) * rn * gw * 0.48, cx + np.sin(a) * rn * gh * 0.48) for a in np.linspace(0, 2 * np.pi, 28)]
            for i in range(len(pts) - 1): _oel_line(grid, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 1.0 - rn * 0.75)
    elif sc == "oel_vu_meter":
        for side, lvl in ((0.26, bass * br * 0.85 + 0.15 * abs(np.sin(ph))), (0.74, mid * br * 0.85 + 0.15 * abs(np.cos(ph)))):
            cy, cx, ry, rx = gw * side, 1, gw * 0.18, gh * 0.82; pts = [(cy + np.sin(a) * ry, cx + np.cos(a) * rx) for a in np.linspace(-0.9, 0.9, 18)]
            for i in range(len(pts) - 1): _oel_line(grid, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 0.5)
            ang = -0.85 + float(np.clip(lvl, 0.0, 1.0)) * 1.7; _oel_line(grid, cy, cx, cy + np.sin(ang) * ry, cx + np.cos(ang) * rx, 1.0)
    elif sc == "oel_speedo":
        cy, cx, ry, rx = gw * 0.5, 1, gw * 0.38, gh * 0.86; pts = [(cy + np.sin(a) * ry, cx + np.cos(a) * rx) for a in np.linspace(-1.15, 1.15, 24)]
        for i in range(len(pts) - 1): _oel_line(grid, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 0.55)
        ang = -1.1 + float(np.clip(0.25 + bass * br * 0.72 + 0.12 * np.sin(ph * 2.0), 0.0, 1.0)) * 2.2; _oel_line(grid, cy, cx, cy + np.sin(ang) * ry, cx + np.cos(ang) * rx, 1.0)
    elif sc == "oel_surfer":
        cyw = int((ph * 28.0) % gw)
        for yi in range(gw):
            whv = int(np.exp(-((((yi - cyw) % gw) - 18) ** 2) / 140.0) * (gh * 0.78))
            if whv > 1: grid[yi, :whv] = 0.32; grid[yi, whv] = 0.92
        sy, sx = (cyw + 16) % gw, int(gh * 0.42)
        if 2 <= sx < gh - 3: grid[max(0, sy - 4):min(gw, sy + 5), sx] = 1.0
    elif sc == "oel_pyramids":
        for pyc, lvl in ((0.22, bass), (0.50, mid), (0.78, high)):
            cy, hp, wp = gw * pyc, max(3, int((0.25 + lvl * br * 0.75) * (gh * 0.85))), gw * 0.11
            _oel_line(grid, cy - wp, 1, cy, hp, 0.95); _oel_line(grid, cy + wp, 1, cy, hp, 0.95); _oel_line(grid, cy - wp, 1, cy + wp, 1, 0.7)
    elif sc == "oel_arcade":
        sy = int(gw * 0.5 + np.sin(ph * 1.1) * (gw * 0.36)); grid[max(0, sy - 4):min(gw, sy + 5), 1:3] = 0.95; grid[max(0, sy - 1):min(gw, sy + 2), 3:5] = 1.0
        for bi in range(4):
            bx = int((ph * 36.0 + bi * 5) % gh)
            if bx > 4: grid[sy, bx] = 1.0
        for ai in range(6):
            ay, ax = int((ai * 61 + np.sin(ph * 2.0 + ai) * 12) % gw), int(gh - 2 - ((ph * 12.0 + ai * 4) % max(4, gh - 5)))
            if 0 <= ay < gw and 4 <= ax < gh: grid[max(0, ay - 2):min(gw, ay + 3), max(4, ax - 1):min(gh, ax + 2)] = 0.85
    overlay_oel_ticker(grid, now_m, cfg)
    cmode = cfg.get("oel_color_mode", "orig")
    if cmode == "orig": cr, cg, cb = OEL_ORIG_RGB.get(sc, (20, 235, 255))
    elif cmode == "wallpaper": cr, cg, cb = r_m, g_m, b_m
    else:
        hx = cfg.get("oel_custom_color", "#00e5ff").lstrip("#")
        cr, cg, cb = int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16)
    gdim = float(cfg.get("oel_grid", 0.14))
    lut = np.array([rgb_to_u32(cr * (k / 255.0), cg * (k / 255.0), cb * (k / 255.0)) for k in range(256)], dtype=np.uint32)
    up = np.repeat(np.repeat(np.clip((grid * 255.0).astype(np.int32), 0, 255), px_sz, axis=0), px_sz, axis=1)
    uh, uw = min(vis_H, up.shape[0]), min(W, up.shape[1])
    patch = up[:uh, :uw].copy()
    if px_sz >= 3:
        gv = int(255 * gdim * 0.45)
        patch[px_sz - 1::px_sz, :] = np.minimum(patch[px_sz - 1::px_sz, :], gv)
        patch[:, px_sz - 1::px_sz] = np.minimum(patch[:, px_sz - 1::px_sz], gv)
    if gdim > 0.01: patch[patch == 0] = int(255 * gdim)
    fb[:uh, :uw] = lut[patch]
def get_tb_classic_buttons(cfg):
    show_esc = bool(cfg.get("tb_show_esc", True))
    fn_mode = bool(cfg.get("tb_fn_layer", False))
    btns = []
    cur_x = 0.004
    if show_esc:
        btns.append({"id": "esc", "label": "esc", "icon": "esc", "x0": cur_x, "x1": cur_x + 0.068, "accent": "esc"})
        cur_x += 0.076
    avail = 0.996 - cur_x
    if fn_mode:
        items = [(f"f{i}", f"F{i}", "fn_key") for i in range(1, 13)] + [("toggle_fn", "ctrl", "fn_btn")]
    else:
        items = [
            ("bri_dn", "☀-", "bri_dn"), ("bri_up", "☀+", "bri_up"),
            ("kbd_dn", "⌨-", "kbd_dn"), ("kbd_up", "⌨+", "kbd_up"),
            ("prev", "⏮", "prev"), ("play", "⏯", "play"), ("next", "⏭", "next"),
            ("mute", "🔇", "mute"), ("vol_dn", "🔉-", "vol_dn"), ("vol_up", "🔊+", "vol_up"),
            ("toggle_fn", "fn", "fn_btn"),
        ]
    n = len(items)
    gap = 0.0055
    bw = (avail - gap * (n - 1)) / n
    for idx, (bid, lbl, ic) in enumerate(items):
        x0 = cur_x + idx * (bw + gap)
        btns.append({"id": bid, "label": lbl, "icon": ic, "x0": x0, "x1": x0 + bw, "accent": "fn" if bid == "toggle_fn" else "std"})
    return btns
_TB_FONT_5X7 = {
    "A": ["01110","10001","10001","11111","10001","10001","10001"],
    "B": ["11110","10001","10001","11110","10001","10001","11110"],
    "D": ["11110","10001","10001","10001","10001","10001","11110"],
    "G": ["01110","10001","10000","10111","10001","10001","01111"],
    "H": ["10001","10001","10001","11111","10001","10001","10001"],
    "I": ["01110","00100","00100","00100","00100","00100","01110"],
    "K": ["10001","10010","10100","11000","10100","10010","10001"],
    "M": ["10001","11011","10101","10101","10001","10001","10001"],
    "O": ["01110","10001","10001","10001","10001","10001","01110"],
    "P": ["11110","10001","10001","11110","10000","10000","10000"],
    "R": ["11110","10001","10001","11110","10100","10010","10001"],
    "U": ["10001","10001","10001","10001","10001","10001","01110"],
    "V": ["10001","10001","10001","10001","10001","01010","00100"],
    "W": ["10001","10001","10001","10101","10101","11011","10001"],
    "Y": ["10001","10001","01010","00100","00100","00100","00100"],
    "%": ["11001","11010","00100","00100","01011","10011","00000"],
    ":": ["00000","00100","00100","00000","00100","00100","00000"],
    "-": ["00000","00000","00000","11111","00000","00000","00000"],
    "+": ["00000","00100","00100","11111","00100","00100","00000"],
    ".": ["00000","00000","00000","00000","00000","00110","00110"],
    "*": ["00110","01001","01001","00110","00000","00000","00000"],
    "E": ["11111","10000","10000","11110","10000","10000","11111"],
    "S": ["01111","10000","10000","01110","00001","00001","11110"],
    "C": ["01111","10000","10000","10000","10000","10000","01111"],
    "F": ["11111","10000","10000","11110","10000","10000","10000"],
    "N": ["10001","11001","10101","10011","10001","10001","10001"],
    "T": ["11111","00100","00100","00100","00100","00100","00100"],
    "L": ["10000","10000","10000","10000","10000","10000","11111"],
    "0": ["01110","10001","10011","10101","11001","10001","01110"],
    "1": ["00100","01100","00100","00100","00100","00100","01110"],
    "2": ["01110","10001","00001","00110","01000","10000","11111"],
    "3": ["11110","00001","00001","01110","00001","00001","11110"],
    "4": ["00010","00110","01010","10010","11111","00010","00010"],
    "5": ["11111","10000","11110","00001","00001","10001","01110"],
    "6": ["01110","10000","10000","11110","10001","10001","01110"],
    "7": ["11111","00001","00010","00100","01000","01000","01000"],
    "8": ["01110","10001","10001","01110","10001","10001","01110"],
    "9": ["01110","10001","10001","01111","00001","00001","01110"],
}
def _tb_draw_label(rgb, y_start, x_start, text, fg, scale=2):
    H_m, W_m, _ = rgb.shape
    cy = y_start
    for ch in str(text).upper():
        g = _TB_FONT_5X7.get(ch)
        if not g:
            cy += 4 * scale
            continue
        for r in range(7):
            for c in range(5):
                if g[r][c] == "1":
                    yy, xx = cy + c * scale, x_start + (6 - r) * scale
                    if 0 <= yy and yy + scale <= H_m and 0 <= xx and xx + scale <= W_m:
                        rgb[yy:yy+scale, xx:xx+scale] = fg
        cy += 6 * scale
def _draw_rounded_pill(rgb, y0, y1, x0, x1, bg_c, brd_c, rad=10):
    hb, wb = y1 - y0, x1 - x0
    if hb < 6 or wb < 6: return
    r = min(rad, hb // 2 - 1, wb // 2 - 1)
    yy, xx = np.ogrid[0:hb, 0:wb]
    dy = np.maximum(np.maximum(r - yy, yy - (hb - 1 - r)), 0)
    dx = np.maximum(np.maximum(r - xx, xx - (wb - 1 - r)), 0)
    dist = np.sqrt(dy * dy + dx * dx)
    sub = rgb[y0:y1, x0:x1]
    sub[dist <= r] = bg_c
    sub[(dist <= r) & (dist >= max(0.0, r - 1.4))] = brd_c
def _draw_tb_icon(rgb, y0, y1, x0, x1, icon, fg):
    cy, cx = (y0 + y1) // 2, (x0 + x1) // 2
    if y1 - y0 < 16 or x1 - x0 < 14: return
    if icon == "esc":
        _tb_draw_label(rgb, max(y0 + 4, cy - 17), max(x0 + 4, cx - 7), "ESC", fg, scale=2)
    elif icon == "fn_btn":
        txt = "FN" if not _TB_CLASSIC_STATE.get("fn_active", False) else "CTL"
        _tb_draw_label(rgb, max(y0 + 4, cy - len(txt)*6), max(x0 + 4, cx - 7), txt, fg, scale=2)
    elif icon == "fn_key":
        lbl = _TB_CLASSIC_STATE.get("cur_lbl", "F1")
        _tb_draw_label(rgb, max(y0 + 3, cy - len(lbl)*6), max(x0 + 4, cx - 7), lbl, fg, scale=2)
    elif icon in ("bri_dn", "bri_up"):
        r = 6 if icon == "bri_dn" else 8
        yy, xx = np.ogrid[y0:y1, x0:x1]
        rgb[y0:y1, x0:x1][(yy - cy)**2 + (xx - cx)**2 <= r*r] = fg
        pts = [(-13,0),(13,0),(0,-13),(0,13),(-9,-9),(-9,9),(9,-9),(9,9)] if icon == "bri_up" else [(-10,0),(10,0),(0,-10),(0,10)]
        for dy, dx in pts:
            if y0 <= cy+dy-1 and cy+dy+2 <= y1 and x0 <= cx+dx-1 and cx+dx+2 <= x1:
                rgb[cy+dy-1:cy+dy+2, cx+dx-1:cx+dx+2] = fg
    elif icon in ("kbd_dn", "kbd_up"):
        if cy - 11 >= y0 and cy + 12 <= y1 and cx - 7 >= x0 and cx + 8 <= x1:
            rgb[cy-11:cy-9, cx-6:cx+7] = fg; rgb[cy+10:cy+12, cx-6:cx+7] = fg
            rgb[cy-11:cy+12, cx-7:cx-5] = fg; rgb[cy-11:cy+12, cx+6:cx+8] = fg
            rgb[cy-7:cy+8, cx-2:cx] = fg
            if icon == "kbd_up": rgb[cy-5:cy+6, cx+2:cx+4] = fg
    elif icon == "prev":
        rgb[cy-10:cy-7, cx-7:cx+8] = fg
        for k in range(10): rgb[cy-5+k, cx-k//2:cx+k//2+1] = fg
    elif icon == "play":
        for k in range(10): rgb[cy-10+k, cx-(9-k)//2:cx+(9-k)//2+1] = fg
        rgb[cy+3:cy+6, cx-7:cx+8] = fg; rgb[cy+8:cy+11, cx-7:cx+8] = fg
    elif icon == "next":
        for k in range(10): rgb[cy-9+k, cx-(9-k)//2:cx+(9-k)//2+1] = fg
        rgb[cy+4:cy+7, cx-7:cx+8] = fg
    elif icon in ("mute", "vol_dn", "vol_up"):
        rgb[cy-9:cy-3, cx-4:cx+5] = fg
        for k in range(6): rgb[cy-3+k, cx-4-k:cx+5+k] = fg
        if icon == "mute":
            for k in range(-5, 6):
                if y0 <= cy+5+k < y1 and x0 <= cx+k < x1:
                    rgb[cy+5+k, cx+k] = [1.0, 0.35, 0.35]; rgb[cy+5+k, cx-k] = [1.0, 0.35, 0.35]
        elif icon == "vol_dn": rgb[cy+6:cy+8, cx-4:cx+5] = fg
        elif icon == "vol_up": rgb[cy+5:cy+7, cx-4:cx+5] = fg; rgb[cy+9:cy+11, cx-6:cx+7] = fg
_TB_CLASSIC_STATE = {"fn_active": False, "cur_lbl": ""}
def render_touchbar_classic(H, W, cfg, active_key=''):
    rgb = np.full((H, W, 3), [0.03, 0.032, 0.038], dtype=np.float32)
    btns = get_tb_classic_buttons(cfg)
    _TB_CLASSIC_STATE["fn_active"] = bool(cfg.get("tb_fn_layer", False))
    flash_id, flash_t = active_key, (time.time() if active_key else 0.0)
    try:
        if os.path.exists("/dev/shm/tb_btn_flash.json"):
            fd_j = json.loads(open("/dev/shm/tb_btn_flash.json").read())
            if float(fd_j.get("t", 0.0)) > flash_t: flash_id, flash_t = fd_j.get("id", ""), float(fd_j.get("t", 0.0))
    except Exception: pass
    is_flashing = (time.time() - flash_t) < 0.22
    for b in btns:
        y0, y1 = max(2, int(b["x0"] * H)), min(H - 2, int(b["x1"] * H))
        if y1 - y0 < 10: continue
        if is_flashing and b["id"] == flash_id:
            bg_c, brd_c, fg_c = [0.32, 0.62, 0.98], [0.78, 0.92, 1.0], [1.0, 1.0, 1.0]
        elif b["accent"] == "fn" and _TB_CLASSIC_STATE["fn_active"]:
            bg_c, brd_c, fg_c = [0.22, 0.42, 0.72], [0.52, 0.76, 1.0], [1.0, 1.0, 1.0]
        elif b["accent"] == "esc":
            bg_c, brd_c, fg_c = [0.22, 0.19, 0.20], [0.48, 0.44, 0.46], [0.96, 0.92, 0.92]
        else:
            bg_c, brd_c, fg_c = [0.16, 0.17, 0.19], [0.34, 0.36, 0.40], [0.92, 0.94, 0.96]
        _draw_rounded_pill(rgb, y0, y1, 5, W - 5, np.array(bg_c, np.float32), np.array(brd_c, np.float32), rad=10)
        _TB_CLASSIC_STATE["cur_lbl"] = b["label"]
        _draw_tb_icon(rgb, y0, y1, 5, W - 5, b["icon"], np.array(fg_c, np.float32))
    return np.clip(rgb, 0.0, 1.0)
def render_osd_slider(H, W, kind, pct):
    pct = max(0, min(100, int(pct)))
    rgb = np.full((H, W, 3), [0.03, 0.035, 0.045], dtype=np.float32)
    y0, y1 = int(H * 0.015), int(H * 0.985)
    _draw_rounded_pill(rgb, y0, y1, 5, W - 5, np.array([0.10, 0.12, 0.15], np.float32), np.array([0.35, 0.42, 0.52], np.float32), rad=11)
    lbl = f"BRI {pct}%" if kind == "bright" else f"VOL {pct}%"
    fg_lbl = np.array([1.0, 0.85, 0.35], np.float32) if kind == "bright" else np.array([0.40, 0.82, 1.0], np.float32)
    _tb_draw_label(rgb, int(H * 0.035), 21, lbl, fg_lbl, scale=2)
    bar_y0, bar_y1 = int(H * 0.145), int(H * 0.965)
    _draw_rounded_pill(rgb, bar_y0, bar_y1, 15, W - 15, np.array([0.05, 0.06, 0.08], np.float32), np.array([0.24, 0.28, 0.34], np.float32), rad=8)
    fill_y1 = bar_y0 + int((bar_y1 - bar_y0) * (pct / 100.0))
    if fill_y1 - bar_y0 >= 8:
        fill_c = np.array([0.96, 0.72, 0.22], np.float32) if kind == "bright" else np.array([0.25, 0.68, 0.98], np.float32)
        _draw_rounded_pill(rgb, bar_y0 + 2, fill_y1 - 2, 18, W - 18, fill_c, np.array([0.9, 0.95, 1.0], np.float32), rad=6)
    return np.clip(rgb, 0.0, 1.0)
