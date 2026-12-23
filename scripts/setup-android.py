import os
from PIL import Image, ImageDraw

RES = os.path.join("android", "app", "src", "main", "res")
MANIFEST = os.path.join("android", "app", "src", "main", "AndroidManifest.xml")

def draw_kuromi(size=512, with_bg=True, scale=0.84, circle=False):
    S = size * 4
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if with_bg:
        bg = (20, 14, 31, 255)
        if circle:
            d.ellipse([0, 0, S - 1, S - 1], fill=bg)
        else:
            d.rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * 0.22), fill=bg)
        pad = int(S * 0.08)
        d.ellipse([pad, pad, S - pad, S - pad], fill=(42, 26, 66, 255))

    def p(nx, ny):
        o = (1.0 - scale) / 2.0
        return (int((o + nx * scale) * S), int((o + ny * scale) * S))

    def bx(x1, y1, x2, y2):
        a, b = p(x1, y1), p(x2, y2)
        return [a[0], a[1], b[0], b[1]]

    blk = (24, 18, 36, 255)
    out = (10, 7, 16, 255)
    pnk = (255, 110, 184, 255)
    lav = (196, 163, 255, 255)
    wht = (255, 253, 250, 255)
    lw = max(2, int(S * scale * 0.016))

    d.polygon([p(0.24, 0.42), p(0.10, 0.14), p(0.16, 0.10), p(0.42, 0.30)], fill=blk, outline=out)
    d.polygon([p(0.76, 0.42), p(0.90, 0.14), p(0.84, 0.10), p(0.58, 0.30)], fill=blk, outline=out)
    d.ellipse(bx(0.06, 0.06, 0.19, 0.19), fill=pnk, outline=out, width=lw)
    d.ellipse(bx(0.81, 0.06, 0.94, 0.19), fill=pnk, outline=out, width=lw)
    d.ellipse(bx(0.16, 0.24, 0.84, 0.86), fill=blk, outline=out, width=lw)
    collar = [p(0.24, 0.78), p(0.32, 0.93), p(0.42, 0.82), p(0.50, 0.95), p(0.58, 0.82), p(0.68, 0.93), p(0.76, 0.78)]
    d.polygon(collar, fill=lav, outline=out)
    d.ellipse(bx(0.295, 0.90, 0.345, 0.95), fill=pnk)
    d.ellipse(bx(0.475, 0.92, 0.525, 0.97), fill=pnk)
    d.ellipse(bx(0.655, 0.90, 0.705, 0.95), fill=pnk)
    d.ellipse(bx(0.25, 0.43, 0.75, 0.81), fill=wht, outline=out, width=lw)
    d.polygon([p(0.36, 0.41), p(0.50, 0.50), p(0.64, 0.41), p(0.50, 0.35)], fill=blk)
    d.ellipse(bx(0.435, 0.285, 0.565, 0.395), fill=pnk)
    d.rounded_rectangle(bx(0.46, 0.365, 0.54, 0.425), radius=int(S * 0.015), fill=pnk)
    d.ellipse(bx(0.462, 0.325, 0.492, 0.362), fill=blk)
    d.ellipse(bx(0.508, 0.325, 0.538, 0.362), fill=blk)
    d.ellipse(bx(0.29, 0.65, 0.39, 0.71), fill=(255, 178, 214, 215))
    d.ellipse(bx(0.61, 0.65, 0.71, 0.71), fill=(255, 178, 214, 215))
    d.ellipse(bx(0.34, 0.55, 0.42, 0.65), fill=blk)
    d.ellipse(bx(0.58, 0.55, 0.66, 0.65), fill=blk)
    d.ellipse(bx(0.355, 0.565, 0.382, 0.595), fill=wht)
    d.ellipse(bx(0.595, 0.565, 0.622, 0.595), fill=wht)
    d.ellipse(bx(0.475, 0.625, 0.525, 0.66), fill=pnk)
    d.arc(bx(0.44, 0.64, 0.56, 0.72), start=15, end=165, fill=blk, width=lw)
    return img.resize((size, size), Image.Resampling.LANCZOS)

def draw_status_icon(size=96):
    S = size * 4
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    W, T = (255, 255, 255, 255), (0, 0, 0, 0)
    p = lambda x, y: (int(x * S), int(y * S))
    bx = lambda x1, y1, x2, y2: [int(x1 * S), int(y1 * S), int(x2 * S), int(y2 * S)]
    d.polygon([p(0.22, 0.44), p(0.08, 0.14), p(0.16, 0.10), p(0.42, 0.30)], fill=W)
    d.polygon([p(0.78, 0.44), p(0.92, 0.14), p(0.84, 0.10), p(0.58, 0.30)], fill=W)
    d.ellipse(bx(0.04, 0.05, 0.19, 0.20), fill=W)
    d.ellipse(bx(0.81, 0.05, 0.96, 0.20), fill=W)
    d.ellipse(bx(0.14, 0.24, 0.86, 0.90), fill=W)
    d.ellipse(bx(0.25, 0.46, 0.75, 0.82), fill=T)
    d.polygon([p(0.36, 0.43), p(0.50, 0.53), p(0.64, 0.43)], fill=W)
    d.ellipse(bx(0.44, 0.31, 0.49, 0.37), fill=T)
    d.ellipse(bx(0.51, 0.31, 0.56, 0.37), fill=T)
    d.ellipse(bx(0.34, 0.57, 0.42, 0.67), fill=W)
    d.ellipse(bx(0.58, 0.57, 0.66, 0.67), fill=W)
    return img.resize((size, size), Image.Resampling.LANCZOS)

os.makedirs(os.path.join(RES, "drawable"), exist_ok=True)
draw_kuromi(192, True, 0.84, True).save(os.path.join(RES, "drawable", "kuromi_avatar.png"))
draw_status_icon(96).save(os.path.join(RES, "drawable", "ic_stat_kuromi.png"))

for folder, (isz, fsz) in {
    "mipmap-mdpi": (48, 108),
    "mipmap-hdpi": (72, 162),
    "mipmap-xhdpi": (96, 216),
    "mipmap-xxhdpi": (144, 324),
    "mipmap-xxxhdpi": (192, 432),
}.items():
    out = os.path.join(RES, folder)
    os.makedirs(out, exist_ok=True)
    draw_kuromi(isz, True, 0.84, False).save(os.path.join(out, "ic_launcher.png"))
    draw_kuromi(isz, True, 0.84, True).save(os.path.join(out, "ic_launcher_round.png"))
    draw_kuromi(fsz, False, 0.62, False).save(os.path.join(out, "ic_launcher_foreground.png"))

os.makedirs(os.path.join(RES, "values"), exist_ok=True)
with open(os.path.join(RES, "values", "ic_launcher_background.xml"), "w", encoding="utf-8") as f:
    f.write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">#140E1F</color>\n</resources>\n')

with open(MANIFEST, "r", encoding="utf-8") as f:
    xml = f.read()

perms = [
    "android.permission.POST_NOTIFICATIONS",
    "android.permission.SCHEDULE_EXACT_ALARM",
    "android.permission.RECEIVE_BOOT_COMPLETED",
]
missing = [f'    <uses-permission android:name="{x}" />' for x in perms if x not in xml]
if missing:
    xml = xml.replace("<application", "\n".join(missing) + "\n\n    <application", 1)
    with open(MANIFEST, "w", encoding="utf-8") as f:
        f.write(xml)

print("Icones da Kuromi e permissoes de notificacao configurados com sucesso!")
