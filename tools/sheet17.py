import os, sys, glob
from PIL import Image, ImageDraw
import resvg_py

fam = sys.argv[1] if len(sys.argv) > 1 else "mixer"
out = sys.argv[2] if len(sys.argv) > 2 else "browser/sheet.png"
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 300
files = sorted(glob.glob(os.path.join(root, "assets", "partners", f"{fam}_*.svg")))
files.sort(key=lambda p: int(os.path.basename(p).split("_")[-1].split(".")[0]))
cols = 3
rows = max(1, (len(files) + cols - 1) // cols)
sheet = Image.new("RGB", (cols * S, rows * (S + 26)), (244, 247, 251))
dr = ImageDraw.Draw(sheet)
for i, f in enumerate(files):
    png = resvg_py.svg_to_bytes(svg_path=f, width=S, height=S)
    im = Image.open(__import__("io").BytesIO(bytes(png))).convert("RGBA")
    bg = Image.new("RGBA", (S, S), (255, 255, 255, 255))
    bg.alpha_composite(im)
    x, y = (i % cols) * S, (i // cols) * (S + 26)
    sheet.paste(bg.convert("RGB"), (x, y))
    dr.text((x + 8, y + S + 6), os.path.basename(f), fill=(40, 44, 60))
os.makedirs(os.path.dirname(out), exist_ok=True)
sheet.save(out)
print("sheet:", out, f"{len(files)} files")
