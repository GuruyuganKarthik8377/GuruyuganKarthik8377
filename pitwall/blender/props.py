"""Printed surfaces for the two indoor scenes: the P1 board and the garage's telemetry screens. Needs Pillow."""
import math, os
from PIL import Image, ImageDraw, ImageFilter
from tex import font, O

# the P1 board
W, H = 1024, 1180
im = Image.new('RGB', (W, H), (178, 12, 22))
d = ImageDraw.Draw(im)
for y in (40, H - 50):
    d.rectangle((44, y, W - 44, y + 10), fill='white')


def middle(text, size, y, sx=1.0):
    f = font(size)
    w = d.textlength(text, font=f)
    d.text(((W - w) / 2 - size * 0.04, y), text, font=f, fill='white')


middle('P1', 720, 60)
middle('VANTAGE', 190, 890)
im.save(O + 'p1.png')

# telemetry: two traces, a lap map and lap times, too small to read but not empty
for k in range(3):
    s = Image.new('RGB', (1024, 600), (7, 8, 10))
    d = ImageDraw.Draw(s)
    for i in range(1, 6):
        d.line((0, i * 100, 700, i * 100), fill=(34, 35, 40), width=2)
    for c, a, base in (((255, 48, 58), 0.0, 170), ((236, 234, 232), 2.0, 420)):
        p = [(x, base + 62 * math.sin(x * 0.012 + k * 2 + a) * math.cos(x * 0.0047 + k) + 26 * math.sin(x * 0.041 + k + a)) for x in range(0, 700, 4)]
        d.line(p, fill=c, width=6, joint='curve')
    for i in range(9):
        y = 40 + i * 60
        d.rectangle((740, y, 762, y + 30), fill=(232, 32, 43) if i == k else (90, 91, 98))
        d.rectangle((780, y + 4, 880 + (i * 37 + k * 11) % 40, y + 26), fill=(196, 196, 200))
        d.rectangle((940, y + 4, 996, y + 26), fill=(255, 90, 96) if i == k else (120, 121, 128))
    s.filter(ImageFilter.GaussianBlur(0.8)).save(O + f'screen{k}.png')
