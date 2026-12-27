"""Prints that belong to nobody's house: what the big stamp leaves behind, and the front of a letter somebody hid."""
from printing import *

house("rts", "void", "postmark_big")


@draw("gold_front", 520, 340, "#e9b83f", scuff=0.35)
def _(c):
    for i in range(24):                                       # the striped rim, in ink on gold
        for y in (0, 324):
            c.poly([(i * 24, y + 16), (i * 24 + 12, y + 16), (i * 24 + 28, y), (i * 24 + 16, y)], RED if i % 2 else "#24407c")
    c.rect(414, 34, 486, 122, WHITE).rect(421, 41, 479, 115, "#20305f").moon(450, 78, 24)
    c.circ(376, 88, 40, None, "#5a3a12", 4).line([(300, 74), (408, 82)], "#5a3a12", 4).line([(300, 90), (408, 98)], "#5a3a12", 4)
    c.text(196, 190, "First Class", "show", 52, "#7c2014", "mm", fit=300)
    c.text(196, 244, "you know who you are", "hand", 34, "#4a2a10", "mm")
