#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成应用图标 icon.ico (马赛克方块风格, 多尺寸)。"""
import os

from PIL import Image, ImageDraw

BLOCKS = [
    (231, 76, 60), (241, 196, 15), (46, 204, 113),
    (52, 152, 219), (155, 89, 182), (26, 188, 156),
    (230, 126, 34), (236, 240, 241), (127, 140, 141),
]


def main():
    img = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((8, 8, 248, 248), radius=48, fill=(45, 45, 45, 255))
    size, gap = 56, 12
    x0 = (256 - 3 * size - 2 * gap) // 2
    y0 = (256 - 3 * size - 2 * gap) // 2
    for i in range(3):
        for j in range(3):
            c = BLOCKS[(i * 3 + j) % len(BLOCKS)]
            d.rounded_rectangle(
                (x0 + i * (size + gap), y0 + j * (size + gap),
                 x0 + i * (size + gap) + size, y0 + j * (size + gap) + size),
                radius=10, fill=(*c, 255))
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icon.ico")
    img.save(out, sizes=[(16, 16), (24, 24), (32, 32), (48, 48),
                         (64, 64), (128, 128), (256, 256)])
    print("已生成:", out)


if __name__ == "__main__":
    main()
