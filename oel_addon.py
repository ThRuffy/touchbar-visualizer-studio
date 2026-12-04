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
    sc = "oel_hotline" if mode_name == "oel_hotline" else (cfg.get("oel_scene", "oel_dolphins") if mode_name == "oel_studio" else mode_name)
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
    if sc == "oel_hotline":
        rgb = np.zeros((gw, gh, 3), dtype=np.float32)
        wh = int(gh * 0.22)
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
        rgb[:, :wh] = [0.10, 0.01, 0.12]
        rgb[:, wh] = [1.0, 0.30, 0.68]
        off_b = int(ph * 16.0)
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
                            rx = wh - 1 - (wx - wh) // 2
                            if 0 <= rx < wh:
                                rgb[wy, rx] = [neon[0] * 0.45, neon[1] * 0.45, neon[2] * 0.45]
            cy += bw + 1
            ib += 1
        off_p = int(ph * 42.0)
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
                for leaf in range(1, 11):
                    ly = cy_top + side * leaf
                    lx_up = ph_h + (2 if leaf < 5 else 1) - (leaf // 3)
                    lx_dn = ph_h - (leaf // 2)
                    for lx in (lx_up, lx_up - 1, lx_dn):
                        if 0 <= ly < gw and wh <= lx < gh:
                            rgb[ly, lx] = dark
            py += 58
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
            for k in range(len(ys) - 1): _oel_line(grid, ys[k], hts[k], ys[k + 1], hts[k + 1], float(np.clip(1.0 - d * 0.65, 0.3, 1.0)))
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
