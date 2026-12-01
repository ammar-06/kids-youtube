"""Contact sheets for the moves reel: 3 crops per move (30 / 55 / 80 %), 5 moves per sheet.
    python cartoon/reel_sheets.py <reel dir> <out prefix>   (after: hyperframes snapshot --at $(cat at.txt))"""
import glob, json, os, re, sys
from PIL import Image, ImageDraw

d, pre = sys.argv[1], sys.argv[2]
log = json.load(open(os.path.join(d, "moves.json")))
fr = sorted(glob.glob(os.path.join(d, "snap", "frame-*.png")), key=lambda p: int(re.search(r"frame-(\d+)", p).group(1)))
assert len(fr) == 3 * len(log), (len(fr), len(log))
CW, CH = 440, 400
for k in range(0, len(log), 5):
    sheet = Image.new("RGB", (CW * 3, CH * 5), "white")
    dr = ImageDraw.Draw(sheet)
    for r, m in enumerate(log[k:k + 5]):
        for c, f in enumerate((0.3, 0.55, 0.8)):
            x = m["x0"] + (m["x1"] - m["x0"]) * f
            h = m["h"]
            box = (int(x - h * 0.95), int(952 - h * 1.55), int(x + h * 0.95), int(952 + h * 0.18))
            im = Image.open(fr[3 * (k + r) + c]).convert("RGB").crop(box).resize((CW, CH))
            sheet.paste(im, (c * CW, r * CH))
        dr.text((8, r * CH + 6), m["move"], fill="black")
    sheet.save(f"{pre}{k // 5:02d}.jpg", quality=85)
print((len(log) + 4) // 5, "sheets")
