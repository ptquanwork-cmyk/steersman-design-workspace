"""Cut the Steersman glass for the menu: golden for the lager, a deeper amber for the session ale."""
from PIL import Image
SRC = r"..\..\02-Posters\Dis poster\output\premium-beer-assets\Steersman-Golden-Beer.png"
i = Image.open(SRC).convert("RGBA")
a = i.split()[3].point(lambda v: 0 if v < 40 else v)  # no halo on the ivory
i.putalpha(a)
i = i.crop(a.point(lambda v: 255 if v > 200 else 0).getbbox())
i.save("assets/glass-golden.png")
h, s, v = i.convert("RGB").convert("HSV").split()
h = h.point(lambda x: x - 6 if 14 <= x <= 48 else x)  # yellow -> amber; foam and black print have no hue to move
v = v.point(lambda x: int(x * .94))
o = Image.merge("HSV", (h, s, v)).convert("RGB").convert("RGBA")
o.putalpha(i.split()[3])
o.save("assets/glass-amber.png")
print(i.size)
