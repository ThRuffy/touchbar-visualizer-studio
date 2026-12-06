import time, threading, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

_CACHE = {}
try:
    _FONT = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSansMono-Bold.ttf", 9)
except Exception:
    _FONT = ImageFont.load_default()

def _glyph(ch):
    g = _CACHE.get(ch)
    if g is None:
        img = Image.new("L", (6, 9), 0)
        ImageDraw.Draw(img).text((0, -1), ch, fill=255, font=_FONT)
        g = (np.array(img)[:8, :6] > 110).astype(np.float32).T[:, ::-1]
        _CACHE[ch] = g
    return g

_TR = {"text": "PIONEER CARROZZERIA OEL  *  TOUCHBAR STUDIO  ", "raw": "", "t0": 0.0, "run": False}

def _poll():
    while True:
        try:
            out = subprocess.check_output(
                ["sudo", "-u", "qwlff", "env", "XDG_RUNTIME_DIR=/run/user/1000", "playerctl", "metadata", "--format", "{{artist}} - {{title}}"],
                stderr=subprocess.DEVNULL, timeout=1.2
            ).decode("utf-8", errors="ignore").strip().strip(" -")
            if out and out != _TR["raw"]:
                _TR["raw"] = out
                _TR["text"] = f"  ***  {out.upper()}  ***  "
                _TR["t0"] = time.monotonic()
            elif not out and _TR["raw"]:
                _TR["raw"] = ""
                _TR["text"] = "PIONEER CARROZZERIA OEL  *  TOUCHBAR STUDIO  "
        except Exception:
            pass
        time.sleep(1.5)

def overlay_oel_ticker(grid, now_m, cfg):
    mode = cfg.get("oel_ticker_mode", "always")
    if mode == "off":
        return
    if not _TR["run"]:
        _TR["run"] = True
        threading.Thread(target=_poll, daemon=True).start()
    if mode == "on_change" and (now_m - _TR["t0"]) > 12.0:
        return
    gw, gh = grid.shape
    if gh < 9 or gw < 20:
        return
    msg = _TR["text"]
    cw = 6
    off = int((now_m * float(cfg.get("oel_ticker_speed", 22.0))) % max(1, len(msg) * cw))
    x0 = gh - 8
    grid[:, max(0, x0 - 1):gh] *= 0.18
    sc, sub = off // cw, off % cw
    for i in range((gw // cw) + 3):
        gl = _glyph(msg[(sc + i) % len(msg)])
        by = i * cw - sub
        ya, yb = max(0, by), min(gw, by + 6)
        if yb > ya:
            grid[ya:yb, x0:gh] = np.maximum(grid[ya:yb, x0:gh], gl[ya - by:yb - by, :])
