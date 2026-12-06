import os, glob, shutil, subprocess
import numpy as np
from PIL import Image, ImageDraw

CUSTOM_DIR = "/home/qwlff/.config/tb-custom-oel"
_CACHE = {}

def ensure_custom_dir():
    os.makedirs(CUSTOM_DIR, exist_ok=True)
    if not glob.glob(os.path.join(CUSTOM_DIR, "*")):
        f1 = []
        for f in range(16):
            im = Image.new("L", (160, 20), 0)
            d = ImageDraw.Draw(im)
            d.rectangle([10, 2, 150, 17], outline=180, width=1)
            d.rectangle([52, 6, 108, 13], outline=140, width=1)
            ang = f * (np.pi / 8.0)
            for cx in (42, 118):
                d.ellipse([cx - 6, 4, cx + 6, 15], outline=240, width=1)
                dx, dy = int(np.cos(ang) * 5), int(np.sin(ang) * 5)
                d.line([cx - dx, 10 - dy, cx + dx, 10 + dy], fill=255, width=1)
            f1.append(im)
        f1[0].save(os.path.join(CUSTOM_DIR, "01_Retro_Cassette_Loop.gif"), save_all=True, append_images=f1[1:], duration=60, loop=0)

        f2 = []
        for f in range(16):
            im = Image.new("L", (160, 20), 0)
            d = ImageDraw.Draw(im)
            ph = (f / 16.0) * 2 * np.pi
            pts = [(x, int(10 + np.sin(x * 0.12 + ph) * 7 * np.sin(x * 0.02))) for x in range(0, 160, 2)]
            d.line(pts, fill=255, width=2)
            f2.append(im)
        f2[0].save(os.path.join(CUSTOM_DIR, "02_Cyber_Wave_Loop.gif"), save_all=True, append_images=f2[1:], duration=55, loop=0)

def list_custom_scenes():
    ensure_custom_dir()
    items = []
    for idx, path in enumerate(sorted(glob.glob(os.path.join(CUSTOM_DIR, "*"))), start=25):
        bn = os.path.basename(path)
        items.append((f"custom:{bn}", f"{idx}. Своя: {os.path.splitext(bn)[0].replace('_', ' ')}"))
    return items

def import_custom_file(src_path):
    ensure_custom_dir()
    base = os.path.splitext(os.path.basename(src_path))[0]
    ext = os.path.splitext(src_path)[1].lower()
    if ext in (".mp4", ".webm", ".mkv", ".avi", ".mov"):
        bn = base + ".mp4"
        dst = os.path.join(CUSTOM_DIR, bn)
        vf = "fps=20,scale=900:-2,crop=900:30:(iw-900)/2:(ih-30)/2"
        subprocess.run(["/usr/bin/ffmpeg", "-y", "-v", "error", "-i", src_path, "-t", "12", "-vf", vf, "-c:v", "libx264", "-crf", "22", "-an", dst], timeout=25)
    else:
        bn = os.path.basename(src_path)
        shutil.copy2(src_path, os.path.join(CUSTOM_DIR, bn))
    for k in list(_CACHE.keys()):
        if k[0] == bn: _CACHE.pop(k, None)
    return f"custom:{bn}"

def delete_custom_scene(scene_id):
    if not str(scene_id).startswith("custom:"):
        return False
    bn = scene_id.split(":", 1)[1]
    path = os.path.join(CUSTOM_DIR, bn)
    if os.path.exists(path):
        os.remove(path)
    for k in list(_CACHE.keys()):
        if k[0] == bn:
            _CACHE.pop(k, None)
    return True

def _load_frames(bn, gw, gh):
    key = (bn, gw, gh)
    if key in _CACHE: return _CACHE[key]
    path = os.path.join(CUSTOM_DIR, bn)
    ext = os.path.splitext(bn)[1].lower()
    frames = []
    try:
        if ext in (".gif", ".webp", ".png", ".jpg", ".jpeg", ".bmp", ".apng"):
            im = Image.open(path)
            n = getattr(im, "n_frames", 1)
            for i in range(0, n, max(1, n // 180)):
                im.seek(i)
                fr = im.convert("RGB").resize((gw, gh), Image.Resampling.BILINEAR)
                frames.append(np.transpose(np.array(fr, dtype=np.float32) / 255.0, (1, 0, 2))[:, ::-1, :])
        else:
            raw = subprocess.check_output(["/usr/bin/ffmpeg", "-v", "error", "-i", path, "-vf", f"fps=20,scale={gw}:{gh}:flags=bilinear", "-t", "15", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], timeout=10)
            fsz = gw * gh * 3
            for i in range(len(raw) // fsz):
                arr = np.frombuffer(raw[i * fsz:(i + 1) * fsz], dtype=np.uint8).reshape((gh, gw, 3)).astype(np.float32) / 255.0
                frames.append(np.transpose(arr, (1, 0, 2))[:, ::-1, :])
    except Exception: pass
    if not frames: frames = [np.zeros((gw, gh, 3), dtype=np.float32)]
    _CACHE[key] = frames
    return frames

def render_custom_oel(fb, vis_H, bn, now_m, cfg, r_m, g_m, b_m, W, rgb_to_u32, overlay_fn):
    px_sz = max(2, min(5, int(cfg.get("oel_pixel", 3))))
    gh, gw = W // px_sz, max(20, vis_H // px_sz)
    frames = _load_frames(bn, gw, gh)
    rgb_grid = frames[int((now_m * 16.0 * float(cfg.get("oel_speed", 1.0))) % len(frames))].copy()
    cmode = cfg.get("oel_color_mode", "orig")
    if cmode == "orig": c_grid = rgb_grid
    else:
        lum = np.mean(rgb_grid, axis=2, keepdims=True)
        if cmode == "wallpaper": cr, cg, cb = r_m / 255.0, g_m / 255.0, b_m / 255.0
        else:
            hx = cfg.get("oel_custom_color", "#00e5ff").lstrip("#")
            cr, cg, cb = int(hx[0:2], 16) / 255.0, int(hx[2:4], 16) / 255.0, int(hx[4:6], 16) / 255.0
        c_grid = lum * np.array([cr, cg, cb], dtype=np.float32)
    t_mask = np.zeros((gw, gh), dtype=np.float32)
    overlay_fn(t_mask, now_m, cfg)
    if np.any(t_mask > 0.01):
        c_grid[:, max(0, gh - 9):gh] *= 0.25
        c_grid[t_mask > 0.5] = np.array([0.08, 0.92, 1.0], dtype=np.float32)
    u32 = ((np.clip(c_grid[:, :, 0] * 255, 0, 255).astype(np.uint32) << 16) | (np.clip(c_grid[:, :, 1] * 255, 0, 255).astype(np.uint32) << 8) | np.clip(c_grid[:, :, 2] * 255, 0, 255).astype(np.uint32))
    up = np.repeat(np.repeat(u32, px_sz, axis=0), px_sz, axis=1)
    uh, uw = min(vis_H, up.shape[0]), min(W, up.shape[1])
    fb[:uh, :uw] = up[:uh, :uw]
