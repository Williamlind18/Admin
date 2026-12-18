import sys
sys.path.insert(0, '/tmp/claude-0/s/088234394265/scratchpad/nodk5/tools')
from gfx5 import *
from PIL import Image
for L, (t1, t2) in dict(no=('IKKE ETSENDE', 'VASKEMASKIN'), da=('IKKE ÆTSENDE', 'VASKEMASKINE')).items():
    fr1 = font('mont_xb', 10); fr1 = font('mont_xb', 10 * 23 / cap_height(fr1))
    R1 = text_layer(t1, fr1, fill=(28, 96, 34, 255), pad=4).rotate(2.5, resample=Image.BICUBIC, expand=True)
    if R1.width > 244: R1 = R1.resize((244, int(R1.height * 244 / R1.width)), Image.LANCZOS)
    fr2 = font('mont_xb', 10); fr2 = font('mont_xb', 10 * 15 / cap_height(fr2))
    R2 = text_layer(t2, fr2, fill=(255, 255, 255, 255), pad=4).rotate(2.0, resample=Image.BICUBIC, expand=True)
    if R2.width > 175: R2 = R2.resize((175, int(R2.height * 175 / R2.width)), Image.LANCZOS)
    R1.save(f'g15/r1_{L}.png'); R2.save(f'g15/r2_{L}.png'); print(L, R1.size, R2.size)
