#!/usr/bin/env python3
"""Gera os ícones do PWA TamaTracker (192, 512, maskable 512, apple-touch 180)."""
import os
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "icons")
S = 4  # supersampling


def persona(size, maskable=False):
    w = size * S
    img = Image.new("RGBA", (w, w), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Fundo (gradiente rosa; na versão maskable a cor cobre a área toda)
    for y in range(w):
        t = y / max(1, w - 1)
        r = int(255 - 10 * t)
        g = int(64 + 70 * t)
        b = int(129 + 42 * t)
        d.line([(0, y), (w, y)], fill=(r, g, b, 255))

    u = w / 100.0  # unidade em porcentagem do tamanho

    # Corpo do ovo (dentro da zona segura de 80% para maskable)
    body = [23 * u, 24 * u, 77 * u, 82 * u]
    d.ellipse(body, fill=(255, 253, 250, 255), outline=(200, 35, 95, 255), width=int(2.6 * u))

    # Antena
    d.line([(50 * u, 25 * u), (50 * u, 14 * u)], fill=(200, 35, 95, 255), width=int(2.6 * u))
    d.ellipse([44 * u, 8 * u, 56 * u, 20 * u], fill=(255, 213, 79, 255), outline=(200, 35, 95, 255), width=int(2 * u))

    # Pés
    for x in (32, 60):
        d.ellipse([x * u, 77 * u, (x + 9) * u, 86 * u], fill=(255, 213, 79, 255), outline=(200, 35, 95, 255), width=int(2 * u))

    # Orelhinhas / topete
    d.ellipse([34 * u, 19 * u, 44 * u, 29 * u], fill=(255, 253, 250, 255), outline=(200, 35, 95, 255), width=int(2.2 * u))
    d.ellipse([56 * u, 19 * u, 66 * u, 29 * u], fill=(255, 253, 250, 255), outline=(200, 35, 95, 255), width=int(2.2 * u))
    # Redesenha parte superior do ovo para cobrir as linhas internas das orelhas
    d.pieslice([23 * u, 24 * u, 77 * u, 82 * u], 180, 360, fill=(255, 253, 250, 255))
    d.arc([23 * u, 24 * u, 77 * u, 82 * u], 180, 360, fill=(200, 35, 95, 255), width=int(2.6 * u))

    # Olhos
    for x in (36, 56):
        d.ellipse([x * u, 43 * u, (x + 9) * u, 54 * u], fill=(55, 40, 55, 255))
        d.ellipse([(x + 1.6) * u, 44.5 * u, (x + 4.4) * u, 47.5 * u], fill=(255, 255, 255, 255))

    # Bochechas
    d.ellipse([29 * u, 55 * u, 37 * u, 60 * u], fill=(255, 155, 185, 220))
    d.ellipse([63 * u, 55 * u, 71 * u, 60 * u], fill=(255, 155, 185, 220))

    # Sorriso
    d.arc([44 * u, 52 * u, 56 * u, 62 * u], 15, 165, fill=(200, 35, 95, 255), width=int(2.2 * u))

    if not maskable:
        # Selo de "obtido" no canto inferior direito
        cx, cy, rad = 78 * u, 78 * u, 12 * u
        d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=(76, 175, 80, 255), outline=(255, 255, 255, 255), width=int(2.5 * u))
        d.line([(cx - 5 * u, cy), (cx - 1 * u, cy + 4 * u), (cx + 6 * u, cy - 4.5 * u)],
               fill=(255, 255, 255, 255), width=int(3 * u), joint="curve")

    return img.resize((size, size), Image.Resampling.LANCZOS)


def rounded_icon(size, radius_ratio=0.22):
    img = persona(size, maskable=False)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, size - 1, size - 1], radius=int(size * radius_ratio), fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    rounded_icon(192).save(os.path.join(OUT, "icon-192.png"), "PNG")
    rounded_icon(512).save(os.path.join(OUT, "icon-512.png"), "PNG")
    persona(512, maskable=True).save(os.path.join(OUT, "icon-maskable-512.png"), "PNG")
    rounded_icon(180, 0.22).save(os.path.join(OUT, "apple-touch-icon.png"), "PNG")
    print("Ícones do app gerados em icons/")


if __name__ == "__main__":
    main()
