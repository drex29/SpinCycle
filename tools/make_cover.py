from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, random
S = 1400
img = Image.new("RGB", (S, S), "#14213d")
d = ImageDraw.Draw(img)
F = "/usr/share/fonts/truetype/dejavu/"
bold = lambda n: ImageFont.truetype(F + "DejaVuSans-Bold.ttf", n)
reg = lambda n: ImageFont.truetype(F + "DejaVuSans.ttf", n)

# washing-machine porthole
cx, cy, R = S // 2, 610, 400
d.ellipse([cx - R - 40, cy - R - 40, cx + R + 40, cy + R + 40], fill="#d9dde3")
d.ellipse([cx - R - 12, cy - R - 12, cx + R + 12, cy + R + 12], fill="#8d96a3")
d.ellipse([cx - R, cy - R, cx + R, cy + R], fill="#5fa8d3")

# tumbling "newspapers" inside the drum
drum = Image.new("RGBA", (S, S), (0, 0, 0, 0))
random.seed(7)
for i in range(14):
    a = i / 14 * 2 * math.pi
    r = random.randint(90, 290)
    x, y = cx + r * math.cos(a), cy + r * math.sin(a)
    w, h = random.randint(150, 230), random.randint(100, 150)
    page = Image.new("RGBA", (w, h), (246, 243, 236, 255))
    pd = ImageDraw.Draw(page)
    pd.rectangle([10, 10, w - 10, 30], fill=(30, 30, 30, 255))
    for ly in range(42, h - 10, 14):
        pd.rectangle([10, ly, w - 10 - random.randint(0, 40), ly + 5], fill=(150, 150, 150, 255))
    page = page.rotate(random.randint(0, 359), expand=True, resample=Image.BICUBIC)
    drum.alpha_composite(page, (int(x - page.width / 2), int(y - page.height / 2)))
mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(mask).ellipse([cx - R, cy - R, cx + R, cy + R], fill=255)
img.paste(drum, (0, 0), Image.composite(drum.getchannel("A"), Image.new("L", (S, S), 0), mask))

# glass glint
glint = Image.new("RGBA", (S, S), (0, 0, 0, 0))
ImageDraw.Draw(glint).arc([cx - R + 50, cy - R + 50, cx + R - 50, cy + R - 50], 200, 250, fill=(255, 255, 255, 120), width=26)
img.paste(glint, (0, 0), glint)

def centred(text, y, font, fill):
    w = d.textlength(text, font=font)
    d.text(((S - w) / 2, y), text, font=font, fill=fill)
centred("SPIN CYCLE", 1080, bold(170), "#fca311")
centred("The day's news, given a quick rinse", 1290, reg(52), "#e5e5e5")
img.save("cover.jpg", quality=90)
print("cover.jpg", img.size)
