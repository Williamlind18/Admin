import sys
from PIL import Image, ImageDraw, ImageFont
FD = '/tmp/claude-0/s/088234394265/scratchpad/fonts_dl/'
T = dict(no=['Kjøp 2 få 2 GRATIS – SALG', 'KUN 21 kr/rengjøring', 'SLUTTER SNART!'],
         da=['Køb 2 få 2 GRATIS – UDSALG', 'KUN 21 kr/rengøring', 'SLUTTER SNART!'])
W, H = 720, 1280
for L, lines in T.items():
    K = 2
    f = ImageFont.truetype(FD + 'Poppins-Bold.ttf', 100); l, t, r, b = f.getbbox('H'); size = 100 * 25 / (b - t)
    f = ImageFont.truetype(FD + 'Poppins-Bold.ttf', int(round(size * K)))
    while max(f.getbbox(x)[2] - f.getbbox(x)[0] for x in lines) > 560 * K: f = ImageFont.truetype(FD + 'Poppins-Bold.ttf', int(f.size * 0.97))
    img = Image.new('RGBA', (W * K, H * K), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    cys = [274, 319, 361]; hl, ht, hr, hb = f.getbbox('H')
    boxes = []
    for s, cy in zip(lines, cys):
        l, t, r, b = f.getbbox(s); w = r - l
        boxes.append((360 * K - w / 2 - 9 * K, (cy - 22) * K, 360 * K + w / 2 + 9 * K, (cy + 22) * K))
    for bx in boxes: d.rounded_rectangle(bx, 10 * K, fill=(255, 255, 255, 255))
    for s, cy in zip(lines, cys):
        l, t, r, b = f.getbbox(s); w = r - l
        d.text((360 * K - w / 2 - l, cy * K - (ht + hb) / 2), s, font=f, fill=(0, 0, 0, 255))
    img.resize((W, H), Image.LANCZOS).save(f'g12/banner_{L}.png'); print(L, f.size / K)
