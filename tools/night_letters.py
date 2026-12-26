"""The letters the Crumples are made of: what one can read when they lie there in the end.   python3 tools/night_letters.py [preview.png]

game/assets/night/crumple_letters.webp   four across, two down, each 512 x 716. The back of the paper is made by the shader.
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "art")]
from printing import *                                    # noqa: E402,F403
from printing import _shop                               # noqa: E402

W, H = 512, 716
OUT = os.path.join(HERE, "..", "game", "assets", "night", "crumple_letters.webp")
LETTERS = []


def letter(bg, rules=None, margin=None):
    def deco(fn):
        c = C(W, H, bg)                                   # noqa: F405
        if rules:
            for y in range(rules[1], H - 30, rules[2]):
                c.rect(0, y, W, y + 1.4, rules[0])
        if margin:
            c.rect(margin[1], 0, margin[1] + 2, H, margin[0])
        fn(c)
        n = len(_shop["ALL"])
        c.done("l%d" % len(LETTERS), scuff=0.25)
        LETTERS.append(_shop["ALL"][n][1][..., :3])
        return fn
    return deco


def write(c, x, y, lines, size=38, ink=INK, step=None, font="hand", seed=1, lean=0.0):   # noqa: F405
    r = random.Random(seed)
    for i, l in enumerate(lines):
        c.text(x + r.uniform(-3, 3) + i * lean, y + i * (step or size * 1.13) + r.uniform(-1.5, 1.5), l, font, size, ink, "lm", fit=W - x - 24)
    return c


@letter("#fbf6e6", ("#c9d8ea", 118, 43), ("#e8a9a4", 74))
def _(c):
    write(c, 92, 62, ["Dear Grandma,"], 44, BLUE)
    write(c, 92, 142, ["the socks arrived.", "All eleven of them.", "They are very warm.", "Do you know where", "the twelfth one is?", "I have not taken the", "others off since May,", "in case it comes", "home."], 40, BLUE, 43)
    write(c, 200, 600, ["Your B."], 46, BLUE)
    c.circ(420, 650, 42, "#b98a5a30").circ(420, 650, 42, None, "#a8743c60", 5)


@letter("#f6efdc")
def _(c):
    c.rect(0, 0, W, 92, "#17427f").text(256, 38, "LOST PROPERTY", "bar", 50, WHITE, space=2).text(256, 74, "Office of Umbrellas", "med", 24, "#c9dcf6")
    write(c, 46, 150, ["Dear Sir or Madam,", "", "your umbrella has", "been found.", "To collect it, please", "come by and describe", "the rain."], 34, INK, 46, "type")
    c.rr(300, 520, 480, 680, 8, None, RED, 6).text(390, 575, "THIRD", "sten", 48, RED).text(390, 630, "AND LAST", "sten", 40, RED, fit=160)
    c.line([(60, 600), (90, 560), (110, 610), (150, 570), (170, 612), (230, 590)], INK, 4)


@letter("#f3e6cc")
def _(c):
    write(c, 50, 70, ["To the 2nd floor"], 44, "#5d2fa8")
    write(c, 50, 160, ["Sorry about the", "trombone.", "", "It was a very good", "trombone.", "", "Sorry also about", "last night's trombone."], 43, "#5d2fa8", 48)
    write(c, 210, 590, ["- 3rd floor"], 46, "#5d2fa8")
    c.circ(116, 610, 44, None, "#5d2fa8", 7).line([(116, 566), (30, 560)], "#5d2fa8", 7).line([(116, 654), (190, 650)], "#5d2fa8", 7)


@letter("#1d2350")
def _(c):
    r = random.Random(5)
    for _i in range(46):
        c.star(r.uniform(10, 500), r.uniform(10, 706), r.uniform(2, 6), "#8f96e8", 4, 0.35)
    c.moon(396, 120, 74)
    write(c, 48, 96, ["Dear Moon,"], 54, "#fdf3d0")
    write(c, 48, 230, ["are you awake as well?", "", "I can see you from", "my bed. If you can see", "me too, please do", "nothing. Then I know."], 42, "#fdf3d0", 52)
    write(c, 60, 640, ["(third window from the left)"], 30, "#b9bdf2")


@letter("#ffd9d2")
def _(c):
    for i in range(13):
        c.poly([(i * 42, 0), (i * 42 + 42, 0), (i * 42 + 21, 40)], (RED, GOLD, "#1fa39a", VIOLET)[i % 4])
    c.text(256, 118, "INVITATION", "show", 66, RED, fit=440)
    write(c, 70, 196, ["It is my birthday!", "Cake! Music!", "Paper hats!"], 46, INK, 56)
    c.text(256, 400, "No. 41, upstairs", "bar", 46, INK).text(256, 448, "tonight at eight", "bar", 40, INK)
    c.poly([(196, 620), (316, 620), (304, 540), (208, 540)], "#f7f3ea").poly([(200, 560), (312, 560), (314, 548), (198, 548)], RED)
    for i in range(3):
        c.rect(226 + i * 28, 506, 233 + i * 28, 540, (GOLD, BLUE, RED)[i]).circ(229.5 + i * 28, 498, 6, "#ff9f2e", ry=10)
    write(c, 120, 672, ["everybody is coming!!"], 38, RED)


@letter("#ecd3a0")
def _(c):
    c.text(256, 56, "TO THE FINDER", "type", 40, "#5b3515", fit=420)
    for pts in ([(40, 150), (120, 120), (200, 160), (290, 130), (420, 170), (470, 260), (440, 380), (480, 470), (400, 540), (270, 520), (180, 550), (70, 500), (50, 380), (80, 280), (40, 150)],):
        c.line(pts, "#7a4b1e", 6)
    for i in range(9):
        c.line([(110 + i * 33, 220 + 60 * math.sin(i * 0.8)), (126 + i * 33, 224 + 60 * math.sin(i * 0.8 + 0.4))], "#7a4b1e", 6)
    c.line([(392, 280), (432, 320)], RED, 12).line([(432, 280), (392, 320)], RED, 12)
    for x, y in ((150, 400), (190, 430), (230, 396)):
        c.poly([(x, y), (x + 40, y), (x + 20, y - 46)], "#5f7a3a").rect(x + 16, y, x + 24, y + 14, "#7a4b1e")
    write(c, 60, 610, ["You are holding it", "upside down."], 44, "#5b3515", 50)


@letter("#eef0ee")
def _(c):
    c.text(256, 58, "The Ministry of Regrets", "show", 40, "#2b3550", fit=440).rect(60, 88, 452, 91, "#2b3550")
    write(c, 50, 150, ["Your ref.: none", "Our ref.: also none", "", "Dear Sir,", "", "we regret to inform", "you that our regrets", "have been lost in", "the post.", "", "We are sorry."], 32, "#2b3550", 42, "type")
    c.line([(270, 640), (300, 600), (320, 650), (350, 606), (360, 640), (450, 620)], BLUE, 5)
    write(c, 268, 676, ["(not in charge)"], 28, "#2b3550")


@letter("#fffdf4")
def _(c):
    write(c, 120, 250, ["I love you."], 74, RED)
    write(c, 130, 420, ["(I wrote it bigger", "on the back.)"], 34, "#6a6474", 42)
    for x, y, k in ((90, 90, 1.0), (430, 610, 0.8)):
        c.poly([(x + math.cos(a) * 0 + k * 26 * (16 * math.sin(a) ** 3) / 16, y - k * 26 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16) for a in [math.tau * i / 40 for i in range(40)]], "#ff9d92")


sheet = np.zeros((H * 2, W * 4, 3), np.float32)
for i, a in enumerate(LETTERS):
    y, x = (i // 4) * H, (i % 4) * W
    sheet[y:y + H, x:x + W] = a
im = Image.fromarray((np.clip(sheet, 0, 1) * 255 + 0.5).astype(np.uint8))
im.save(OUT, quality=88, method=6)
print(len(LETTERS), "letters,", os.path.getsize(OUT) // 1024, "kB")
if len(sys.argv) > 1:
    im.resize((1536, 1074), Image.LANCZOS).save(sys.argv[1])
