#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成一张示例图片 sample.png (风景风格渐变), 用于快速体验马赛克工具。"""
import os

from PIL import Image, ImageDraw

W, H = 1600, 1200


def main():
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)

    # 天空渐变
    for y in range(H):
        t = y / H
        r = int(80 + t * 40)
        g = int(150 + t * 30)
        b = int(235 - t * 60)
        d.line((0, y, W, y), fill=(r, g, b))

    # 太阳
    d.ellipse((1150, 180, 1350, 380), fill=(255, 235, 150))
    d.ellipse((1170, 200, 1330, 360), fill=(255, 245, 190))

    # 远山
    d.polygon([(0, 700), (300, 380), (650, 720)], fill=(90, 110, 130))
    d.polygon([(400, 720), (800, 420), (1250, 740)], fill=(70, 95, 120))
    d.polygon([(1000, 740), (1350, 460), (1600, 700)], fill=(80, 100, 125))

    # 草地
    d.rectangle((0, 700, W, H), fill=(70, 140, 70))
    for y in range(700, H, 24):
        off = (y - 700) % 48
        d.line((0, y, W, y), fill=((60 + off) % 40 + 50, (130 + off) % 50 + 90, 60), width=6)

    # 房子
    d.rectangle((500, 720, 760, 900), fill=(225, 225, 220))
    d.polygon([(470, 720), (630, 610), (790, 720)], fill=(160, 70, 60))
    d.rectangle((540, 780, 600, 900), fill=(110, 75, 45))
    d.rectangle((660, 760, 720, 820), fill=(140, 190, 230))

    # 树
    for tx in (950, 1080, 1300):
        d.rectangle((tx, 760, tx + 30, 900), fill=(110, 75, 45))
        d.ellipse((tx - 70, 600, tx + 100, 790), fill=(40, 110, 45))
        d.ellipse((tx - 45, 550, tx + 75, 690), fill=(50, 125, 50))

    # 小路
    d.polygon([(600, 1200), (680, 1000), (760, 1000), (880, 1200)], fill=(190, 170, 140))

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample.png")
    img.save(out)
    print("已生成:", out)


if __name__ == "__main__":
    main()
