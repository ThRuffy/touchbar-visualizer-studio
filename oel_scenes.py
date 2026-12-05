import numpy as np

OEL_SCENES = [
    ("oel_demo", "00. Авто-демо микс (все 25 сцен)", (20, 235, 255)),
    ("oel_dolphins", "01. Pioneer: Дельфины (прыжки и волны)", (20, 235, 255)),
    ("oel_highway", "02. Pioneer: Ночное шоссе (перспектива)", (20, 235, 255)),
    ("oel_starfield", "03. Pioneer: Звёздный гиперпрыжок", (80, 210, 255)),
    ("oel_city", "04. Pioneer: Ночной мегаполис (башни)", (20, 235, 255)),
    ("oel_f1", "05. Pioneer: Формула-1 (гоночная трасса)", (0, 240, 220)),
    ("oel_heli", "06. Pioneer: Вертолёт над заливом", (30, 230, 255)),
    ("oel_train", "07. Pioneer: Экспресс Синкансэн и Фудзи", (40, 225, 255)),
    ("oel_aquarium", "08. Pioneer: Подводный мир и пузырьки", (0, 245, 210)),
    ("oel_jet_hud", "09. Pioneer: Авиагоризонт и HUD истребителя", (40, 255, 140)),
    ("oel_sphere", "10. Carrozzeria: 3D-Глобус (вращение)", (20, 235, 255)),
    ("oel_cube", "11. Carrozzeria: 3D-Куб в перспективе", (50, 220, 255)),
    ("oel_tunnel", "12. Carrozzeria: Туннель гиперскорости", (0, 200, 255)),
    ("oel_terrain", "13. Carrozzeria: 3D-Ландшафт гор", (20, 240, 230)),
    ("oel_horses", "14. Kenwood: Скачущие лошади", (255, 185, 30)),
    ("oel_shuttle", "15. Kenwood: Старт космического шаттла", (255, 165, 25)),
    ("oel_satellite", "16. Kenwood: Спутник на орбите Земли", (70, 220, 255)),
    ("oel_lightning", "17. Sony Xplod: Плазменные молнии", (255, 65, 55)),
    ("oel_atom", "18. Sony Xplod: Атомный реактор", (255, 80, 50)),
    ("oel_sonar", "19. Sony Xplod: Ударная волна (Sonar)", (255, 70, 60)),
    ("oel_vu_meter", "20. Alpine: Стрелочные VU-метры", (45, 255, 130)),
    ("oel_speedo", "21. Alpine: Спидометр и тахометр", (255, 175, 25)),
    ("oel_surfer", "22. JVC: Серфер в трубе волны", (25, 230, 255)),
    ("oel_pyramids", "23. JVC: 3D-Пирамиды эквалайзера", (60, 215, 255)),
    ("oel_arcade", "24. Retro Arcade: Истребитель и астероиды", (50, 255, 150)),
]
OEL_ORIG_RGB = {k: rgb for k, _, rgb in OEL_SCENES}

def _draw_line(grid, y0, x0, y1, x1, val=1.0):
    gw, gh = grid.shape
    steps = max(abs(int(y1) - int(y0)), abs(int(x1) - int(x0)), 1)
    ys = np.linspace(y0, y1, steps + 1).astype(np.int32)
    xs = np.linspace(x0, x1, steps + 1).astype(np.int32)
    m = (ys >= 0) & (ys < gw) & (xs >= 0) & (xs < gh)
    grid[ys[m], xs[m]] = np.maximum(grid[ys[m], xs[m]], val)

def render_pioneer_oel(fb, vis_H, mode_name, vals, now_m, cfg, r_m, g_m, b_m, W, rgb_to_u32):
    st = getattr(render_pioneer_oel, "st", None)
    if st is None:
        rng = np.random.default_rng(6400)
        stars = np.column_stack([rng.uniform(-1.0, 1.0, 100), rng.uniform(-1.0, 1.0, 100), rng.uniform(0.05, 1.0, 100)])
        st = {"t0": now_m, "phase": 0.0, "demo_idx": 1, "demo_t": now_m, "stars": stars, "bld_w": rng.integers(8, 22, 60), "bld_h": rng.integers(5, 16, 60), "win_mask": rng.random((60, 16, 22)) > 0.48}
        render_pioneer_oel.st = st
    dt = min(0.1, max(0.001, now_m - st["t0"]))
    st["t0"] = now_m
    bass = float(np.mean(vals[:12])) / 255.0
    mid = float(np.mean(vals[12:36])) / 255.0
    high = float(np.mean(vals[36:])) / 255.0
    spd = float(cfg.get("oel_speed", 1.0))
    br = float(cfg.get("oel_bass", 1.0))
    st["phase"] += dt * spd * (1.0 + bass * br * 2.0)
    ph = st["phase"]
    sc = cfg.get("oel_scene", "oel_dolphins") if mode_name == "oel_studio" else mode_name
    if sc == "oel_demo":
        all_ids = [k for k, _, _ in OEL_SCENES if k != "oel_demo"]
        if now_m - st["demo_t"] > 10.0:
            st["demo_t"] = now_m
            st["demo_idx"] = (st["demo_idx"] + 1) % len(all_ids)
        sc = all_ids[st["demo_idx"]]
    px_sz = max(2, min(5, int(cfg.get("oel_pixel", 3))))
    gh, gw = W // px_sz, max(20, vis_H // px_sz)
    grid = np.zeros((gw, gh), dtype=np.float32)

    if sc == "oel_dolphins":
        hor = int(gh * 0.48)
        for row in range(hor):
            d = 1.0 - (row / max(1, hor))
            amp = (0.8 + d * 2.3) * (1.0 + bass * br * 0.6)
            cr = np.sin(np.arange(gw) * (0.045 + d * 0.05) + ph * (2.2 + d * 2.8) + row * 0.55) * amp
            grid[:, row] = np.clip(0.22 + 0.58 * np.clip(cr / max(1.0, amp), 0, 1) * (0.45 + 0.55 * (1 - d)) + ((np.arange(gw) + row) % 2 == 0) * 0.14, 0, 0.85)
        grid[:, hor] = 0.75
        for d_i in range(2):
            cyc = (ph * 0.42 + d_i * 0.5) % 1.0
            dyc, dxc = int(gw * (0.14 + 0.72 * cyc)), hor + np.sin(cyc * np.pi) * (gh * (0.44 + bass * br * 0.14)) - gh * 0.10
            pit = np.cos(cyc * np.pi) * 0.85
            if dxc > 1:
                for bt in np.linspace(-1.0, 1.0, 26):
                    bx = bt * 14.0
                    th = (1.0 - bt ** 2) * 3.2 + (2.2 if -0.15 < bt < 0.15 else 0.0)
                    if bt < -0.78: th = abs(bt + 0.78) * 14.0
                    ry, rx = int(dyc + bx * np.cos(pit)), int(dxc + bx * np.sin(pit))
                    for ox in range(-max(1, int(th)) // 2, max(1, int(th)) + 1):
                        if 0 <= ry < gw and 0 <= rx + ox < gh: grid[ry, rx + ox] = 1.0
    elif sc == "oel_highway":
        hor = int(gh * 0.52)
        mtn = (np.sin(np.arange(gw) * 0.03 + ph * 0.15) * 0.5 + np.cos(np.arange(gw) * 0.075 - ph * 0.08) * 0.5 + 1.0) * (gh * 0.18)
        for yi in range(gw):
            mh = int(mtn[yi])
            if mh > 0:
                grid[yi, hor:min(gh, hor + mh)] = 0.28
                if hor + mh < gh: grid[yi, hor + mh] = 0.8
        vp = gw * 0.5 + np.sin(ph * 0.35) * (gw * 0.14)
        for row in range(hor):
            t = 1.0 - (row / max(1, hor))
            hw, yc = 4.0 + t * (gw * 0.34), vp + np.sin(ph * 0.35) * (1.0 - t) * 18.0
            for yy in (int(yc - hw), int(yc + hw)):
                if 0 <= yy < gw: grid[yy, row] = 0.95
            if ((t * 14.0 - ph * 5.5) % 1.0) < 0.48 and 0 <= int(yc) < gw: grid[int(yc), row] = 0.9
    elif sc == "oel_starfield":
        stars = st["stars"]
        stars[:, 2] -= dt * spd * (0.45 + bass * br * 1.45)
        rst = stars[:, 2] <= 0.03
        if np.any(rst):
            rng = np.random.default_rng()
            stars[rst, 0], stars[rst, 1], stars[rst, 2] = rng.uniform(-1.0, 1.0, int(np.sum(rst))), rng.uniform(-1.0, 1.0, int(np.sum(rst))), 1.0
        for sx_n, sy_n, sz in stars:
            px, py = int(gw * 0.5 + (sx_n / sz) * gw * 0.46), int(gh * 0.5 + (sy_n / sz) * gh * 0.46)
            if 0 <= px < gw and 0 <= py < gh: grid[px, py] = max(grid[px, py], float(np.clip(1.15 - sz, 0.25, 1.0)))
    elif sc == "oel_city":
        wh = int(gh * 0.26)
        grid[:, wh] = 0.65
        cy, ib, off = 0, 0, int(ph * 3.0)
        while cy < gw:
            bi = (ib + off // 16) % 60
            bw, bh = int(st["bld_w"][bi]), min(gh - wh - 2, int(st["bld_h"][bi] + bass * br * 3.0))
            y0, y1 = cy, min(gw, cy + bw - 1)
            if y1 > y0 and bh > 2:
                grid[y0:y1, wh + 1:wh + 1 + bh] = 0.22
                grid[y0:y1, wh + bh] = 0.85
                for wy in range(y0 + 2, y1 - 1, 2):
                    for wx in range(wh + 2, wh + bh - 1, 2):
                        if st["win_mask"][bi, (wx - wh) % 16, (wy - y0) % 22]:
                            grid[wy, wx] = 0.92
                            rx = wh - 1 - (wx - wh) // 2
                            if 0 <= rx < wh: grid[wy, rx] = 0.45
            cy += bw + 1
            ib += 1

    elif sc == "oel_f1":
        hor = int(gh * 0.55)
        grid[:, hor] = 0.7
        for row in range(hor):
            t = 1.0 - (row / max(1, hor))
            hw, yc = 6.0 + t * (gw * 0.36), gw * 0.5 + np.sin(ph * 0.5) * (1.0 - t) * 22.0
            curb = 0.95 if ((t * 18.0 - ph * 8.0) % 1.0) < 0.5 else 0.35
            for yy in (int(yc - hw), int(yc + hw)):
                if 0 <= yy < gw: grid[yy, row] = curb
        car_y = int(gw * 0.5 + np.sin(ph * 0.5) * 10.0)
        grid[max(0, car_y - 12):min(gw, car_y + 13), 1:4] = 0.95
        grid[max(0, car_y - 6):min(gw, car_y + 7), 4:9] = 0.85
    elif sc == "oel_heli":
        wh = int(gh * 0.25)
        grid[:, wh] = 0.6 + 0.2 * np.sin(np.arange(gw) * 0.2 + ph * 4.0)
        hy, hx = int(gw * 0.5 + np.sin(ph * 0.6) * (gw * 0.28)), int(gh * 0.62 + np.cos(ph * 1.3) * (gh * 0.14 + bass * br * 2.0))
        if 4 <= hx < gh - 4:
            grid[max(0, hy - 9):min(gw, hy + 10), hx - 2:hx + 3] = 0.95
            grid[max(0, hy - 22):max(0, hy - 8), hx] = 0.85
            rot_w = int(abs(np.sin(ph * 18.0)) * 24) + 4
            grid[max(0, hy - rot_w):min(gw, hy + rot_w + 1), min(gh - 1, hx + 4)] = 1.0
    elif sc == "oel_train":
        fuji_y = int(gw * 0.72)
        for dy in range(-45, 46):
            if 0 <= fuji_y + dy < gw:
                fh = int((1.0 - abs(dy) / 46.0) * (gh * 0.65))
                if fh > 2: grid[fuji_y + dy, 4:4 + fh] = 0.25 if fh < gh * 0.45 else 0.85
        grid[:, 3] = 0.8
        ty = int((ph * 55.0) % (gw + 160)) - 140
        for seg in range(4):
            y_a, y_b = max(0, ty + seg * 34), min(gw, ty + seg * 34 + 31)
            if y_b > y_a:
                grid[y_a:y_b, 4:10] = 0.95
                grid[y_a + 2:y_b - 2:4, 6:8] = 0.25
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
        cy, cx, roll, poff = gw * 0.5, gh * 0.5, np.sin(ph * 0.65) * 0.35, np.cos(ph * 0.45) * (gh * 0.18)
        _draw_line(grid, cy - np.cos(roll) * gw * 0.35, cx + poff - np.sin(roll) * gw * 0.35, cy + np.cos(roll) * gw * 0.35, cx + poff + np.sin(roll) * gw * 0.35, 0.85)
        _draw_line(grid, cy - 8, cx, cy + 8, cx, 1.0)
        _draw_line(grid, cy, cx - 3, cy, cx + 3, 1.0)
    elif sc == "oel_sphere":
        cy, cx, rad_y, rad_x = gw * 0.5, gh * 0.5, min(gw * 0.28, gh * 1.6), gh * 0.44
        for lon in np.linspace(0, np.pi, 7, endpoint=False):
            a = lon + ph * 0.9
            pts = [(cy + np.sin(lat) * np.sin(a) * rad_y, cx + np.cos(lat) * rad_x) for lat in np.linspace(0, np.pi, 18)]
            for i in range(len(pts) - 1): _draw_line(grid, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 0.85)
    elif sc == "oel_cube":
        cy, cx, a1, a2, verts = gw * 0.5, gh * 0.5, ph * 1.1, ph * 0.75, []
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    x, z = sx * np.cos(a1) - sz * np.sin(a1), sx * np.sin(a1) + sz * np.cos(a1)
                    y, z = sy * np.cos(a2) - z * np.sin(a2), sy * np.sin(a2) + z * np.cos(a2)
                    sc_f = (2.8 + bass * br * 0.7) / (3.6 + z)
                    verts.append((cy + x * sc_f * gh * 0.55, cx + y * sc_f * gh * 0.42))
        for i, j in [(0,1),(0,2),(0,4),(1,3),(1,5),(2,3),(2,6),(3,7),(4,5),(4,6),(5,7),(6,7)]: _draw_line(grid, verts[i][0], verts[i][1], verts[j][0], verts[j][1], 0.95)
    elif sc == "oel_tunnel":
        cy, cx = gw * 0.5 + np.sin(ph * 0.4) * (gw * 0.12), gh * 0.5
        for k in range(7):
            z = ((k / 7.0 - (ph * 0.55) % (1.0 / 7.0)) % 1.0)
            if z < 0.05: continue
            hw_y, hw_x, bv = (gw * 0.48) * z, (gh * 0.48) * z, float(np.clip(z * 1.1, 0.25, 1.0))
            _draw_line(grid, cy - hw_y, cx - hw_x, cy + hw_y, cx - hw_x, bv)
            _draw_line(grid, cy - hw_y, cx + hw_x, cy + hw_y, cx + hw_x, bv)
            _draw_line(grid, cy - hw_y, cx - hw_x, cy - hw_y, cx + hw_x, bv)
            _draw_line(grid, cy + hw_y, cx - hw_x, cy + hw_y, cx + hw_x, bv)
    elif sc == "oel_terrain":
        for ri in range(6):
            d = (ri + (ph * 1.4) % 1.0) / 6.0
            ys = np.arange(0, gw, 2)
            hts = gh * (0.15 + (1.0 - d) * 0.65) + (np.sin(ys * 0.06 + ri * 1.7 + ph * 0.8) + np.cos(ys * 0.13 - ri)) * (gh * 0.12 * (1.0 - d * 0.5))
            for k in range(len(ys) - 1): _draw_line(grid, ys[k], hts[k], ys[k + 1], hts[k + 1], float(np.clip(1.0 - d * 0.65, 0.3, 1.0)))
    elif sc == "oel_horses":
        grid[:, 1] = 0.75
        for hi in range(3):
            hy, hx = int(((ph * 24.0 + hi * 48) % (gw + 30)) - 15), int(3 + abs(np.sin(ph * 9.0 + hi * 1.5)) * 2.5)
            if 0 <= hy < gw and hx + 5 < gh:
                grid[max(0, hy - 5):min(gw, hy + 6), hx:hx + 3] = 0.95
                grid[min(gw - 1, hy + 4):min(gw, hy + 7), hx + 3:hx + 6] = 0.95
    elif sc == "oel_shuttle":
        sy, sx = int(gw * 0.5), int(2 + (((ph * 0.25) % 1.0) ** 2) * (gh + 12))
        for dx in range(12):
            if 0 <= sx + dx < gh:
                w_r = 3 if dx < 8 else max(1, (12 - dx))
                grid[max(0, sy - w_r):min(gw, sy + w_r + 1), sx + dx] = 0.95
    elif sc == "oel_satellite":
        for yi in range(gw):
            c = int((1.0 - ((yi - gw * 0.5) / (gw * 0.5)) ** 2) * (gh * 0.28))
            if c > 0:
                grid[yi, :c] = 0.25
                grid[yi, c] = 0.8
        sy, sx = int(gw * 0.5 + np.sin(ph * 0.45) * (gw * 0.34)), int(gh * 0.62 + np.cos(ph * 0.45) * (gh * 0.14))
        if 3 <= sx < gh - 3:
            grid[max(0, sy - 3):min(gw, sy + 4), sx - 2:sx + 3] = 0.95
            grid[max(0, sy - 14):min(gw, sy + 15), sx] = 0.75
