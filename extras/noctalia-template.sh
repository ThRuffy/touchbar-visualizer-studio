#!/usr/bin/env bash
RAW_COLOR="{{ colors.source_color.default.hex }}"
ACCENT=$(python3 -c "import colorsys, sys
h = sys.argv[1].lstrip('#')
r, g, b = [int(h[i:i+2], 16)/255.0 for i in (0, 2, 4)]
hue, sat, val = colorsys.rgb_to_hsv(r, g, b)
val = 1.0
nr, ng, nb = [int(round(c * 255)) for c in colorsys.hsv_to_rgb(hue, sat, val)]
print(f'#{nr:02x}{ng:02x}{nb:02x}')" "$RAW_COLOR")

CFG="$HOME/.config/tb-visualizer.json"
if [ -f "$CFG" ]; then
    python3 -c "import json, sys; p, c = sys.argv[1], sys.argv[2]; d = json.load(open(p)); d['color'] = c; d['use_noctalia'] = False; json.dump(d, open(p, 'w'), indent=2)" "$CFG" "$ACCENT"
fi
