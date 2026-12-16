#!/usr/bin/env python3
"""Desenha assets/print.png e assets/demo.gif com PIL (porta, cadeados, relógio)."""
import math
import os

from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def fonte(tamanho, negrito=False):
    return ImageFont.truetype(SERIF_B if negrito else SERIF, tamanho)


def cadeado(d, x, y, numero, aberto):
    """Cadeado de latão; arco girado quando aberto."""
    if aberto:
        d.arc([x - 26, y - 44, x + 22, y + 4], start=140, end=360,
              fill=(154, 154, 162), width=9)
    else:
        d.arc([x - 20, y - 42, x + 20, y + 2], start=180, end=360,
              fill=(154, 154, 162), width=9)
        d.line([x - 20, y - 20, x - 20, y], fill=(154, 154, 162), width=9)
        d.line([x + 20, y - 20, x + 20, y], fill=(154, 154, 162), width=9)
    d.rounded_rectangle([x - 30, y - 4, x + 30, y + 44], radius=8,
                        fill=(201, 151, 63), outline=(122, 90, 30), width=3)
    d.ellipse([x - 6, y + 12, x + 6, y + 24], fill=(36, 26, 18))
    d.rectangle([x - 3, y + 20, x + 3, y + 34], fill=(36, 26, 18))
    d.text((x, y - 62), str(numero), font=fonte(20, True),
           fill=(246, 236, 210), anchor="mm")


def relogio(d, cx, cy, raio, restante_s):
    d.ellipse([cx - raio - 12, cy - raio - 12, cx + raio + 12, cy + raio + 12],
              fill=(74, 47, 24), outline=(201, 151, 63), width=5)
    d.ellipse([cx - raio, cy - raio, cx + raio, cy + raio], fill=(246, 236, 210))
    for n in range(1, 13):
        a = n * math.pi / 6
        d.text((cx + (raio - 22) * math.sin(a), cy - (raio - 22) * math.cos(a)),
               str(n * 5), font=fonte(17, True), fill=(58, 38, 18), anchor="mm")
    ang_min = math.radians(restante_s / 10)
    ang_seg = math.radians((restante_s % 60) * 6)
    d.line([cx, cy, cx + (raio - 34) * math.sin(ang_min),
            cy - (raio - 34) * math.cos(ang_min)], fill=(58, 38, 18), width=7)
    d.line([cx, cy, cx + (raio - 24) * math.sin(ang_seg),
            cy - (raio - 24) * math.cos(ang_seg)], fill=(179, 64, 46), width=4)
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(201, 151, 63),
              outline=(58, 38, 18), width=2)


def cena(abertos, restante_s, recado):
    img = Image.new("RGB", (1200, 750), (23, 16, 8))
    d = ImageDraw.Draw(img)
    for x in range(0, 1200, 122):  # parede de tábuas
        d.rectangle([x, 0, x + 118, 750], fill=(28, 18, 9))
    d.text((600, 44), "ARA 880 · ESCAPE ROOMS", font=fonte(38, True),
           fill=(232, 200, 122), anchor="mm")
    d.text((600, 84), "O Cofre do Relojoeiro — seis cadeados, sessenta minutos, uma porta.",
           font=fonte(20), fill=(203, 184, 148), anchor="mm")

    # relógio regressivo à esquerda
    relogio(d, 185, 300, 118, restante_s)
    mm, ss = divmod(restante_s, 60)
    d.text((185, 478), f"{mm:02d}:{ss:02d}", font=fonte(52, True),
           fill=(224, 90, 65) if restante_s <= 300 else (232, 200, 122),
           anchor="mm")
    d.text((185, 532), "o relógio não espera", font=fonte(19),
           fill=(203, 184, 148), anchor="mm")

    # a porta trancada no centro
    d.rectangle([408, 118, 792, 706], fill=(18, 11, 5), outline=(58, 38, 18), width=8)
    for i, x in enumerate(range(424, 730, 58)):
        d.rectangle([x, 134, x + 54, 690],
                    fill=(90, 58, 32) if i % 2 == 0 else (76, 48, 24))
    for y in (196, 398, 596):  # cintas de ferro
        d.rectangle([424, y, 776, y + 34], fill=(43, 43, 46))
        for x in range(452, 776, 52):
            d.ellipse([x - 6, y + 11, x + 6, y + 23], fill=(138, 138, 144))
    for y_base, inclina in ((300, -26), (510, 22)):  # correntes
        for x in range(414, 790, 26):
            y = y_base + inclina * (x - 414) // 376
            d.ellipse([x, y, x + 20, y + 14], outline=(85, 85, 92), width=4)
    d.ellipse([686, 428, 750, 492], outline=(201, 151, 63), width=9)  # argola
    d.rounded_rectangle([702, 502, 734, 552], radius=8, fill=(201, 151, 63),
                        outline=(122, 90, 30), width=3)  # fechadura
    d.ellipse([713, 516, 723, 526], fill=(36, 26, 18))
    d.rectangle([715, 522, 721, 540], fill=(36, 26, 18))
    posicoes = [(486, 272), (600, 246), (706, 278), (486, 486), (600, 514), (682, 478)]
    for i, (x, y) in enumerate(posicoes):
        cadeado(d, x, y, i + 1, aberto=i < abertos)

    # placa de enigmas à direita
    d.rectangle([830, 140, 1160, 620], fill=(240, 228, 196),
                outline=(74, 47, 24), width=8)
    d.text((995, 182), "Placa dos enigmas", font=fonte(26, True),
           fill=(58, 38, 18), anchor="mm")
    titulos = ["Fechadura da entrada", "O relógio parado", "A gaveta secreta",
               "Cofre de engrenagens", "O mapa na parede", "A porta final"]
    metas = ["6 min · dif. 2/5", "9 min · dif. 3/5", "7 min · dif. 2/5",
             "12 min · dif. 4/5", "8 min · dif. 3/5", "10 min · dif. 5/5"]
    for i, (titulo, meta) in enumerate(zip(titulos, metas)):
        y = 232 + i * 62
        estado = "aberto" if i < abertos else "trancado"
        cor = (46, 110, 60) if i < abertos else (179, 64, 46)
        d.text((852, y), f"{i + 1}. {titulo}", font=fonte(19, True),
               fill=(58, 38, 18))
        d.text((852, y + 26), meta, font=fonte(16), fill=(122, 90, 30))
        d.text((1140, y + 26), estado, font=fonte(16, True), fill=cor, anchor="rm")
    d.text((600, 722), recado, font=fonte(22, True), fill=(232, 200, 122),
           anchor="mm")
    return img


def main():
    assets = os.path.join(RAIZ, "assets")
    os.makedirs(assets, exist_ok=True)
    cena(3, 41 * 60 + 7,
         "cadeados 3/6 · caminho crítico 37 min · estimado 40.8 min").save(
        os.path.join(assets, "print.png"))
    quadros = []
    for abertos in range(7):
        restante = 3600 - abertos * 480
        recado = ("A PORTA SE ABRIU! 1880 pontos · 8 min de folga"
                  if abertos == 6 else
                  f"clac! cadeados {abertos}/6 abertos")
        quadro = cena(abertos, restante, recado).resize((800, 500))
        quadros.append(quadro)
    quadros[0].save(os.path.join(assets, "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=1100, loop=0)
    print("print.png e demo.gif desenhados em assets/")


if __name__ == "__main__":
    main()
