#!/usr/bin/env python3
"""Gera um buquê de flores em SVG/HTML em um único arquivo."""

from __future__ import annotations

import argparse
import math
import random
import webbrowser
from pathlib import Path


def gerar_svg(seed: int | None = None, mensagem: str = "Com carinho") -> str:
    rng = random.Random(seed)

    paletas = [
        ("#ff4d8d", "#ff9ebb", "#ffd166"),
        ("#ff6b6b", "#ffa8a8", "#ffe066"),
        ("#9b5de5", "#d8b4fe", "#fde68a"),
        ("#f15bb5", "#f9a8d4", "#fef08a"),
    ]

    # (cx, cy, raio, rotacao_deg)
    flores = [
        (210, 205, 42, -22),
        (285, 165, 48, -10),
        (360, 155, 52, 0),
        (435, 165, 48, 12),
        (510, 205, 42, 24),
        (250, 255, 40, -15),
        (360, 235, 54, 4),
        (470, 255, 40, 16),
    ]

    centro_base_x, centro_base_y = 360, 470
    elementos: list[str] = []

    # Folhas de fundo
    folhas = [
        (170, 275, -48, 72, 24),
        (235, 295, -28, 78, 26),
        (360, 290, 0, 88, 28),
        (485, 295, 28, 78, 26),
        (550, 275, 48, 72, 24),
    ]
    for fx, fy, ang, rx, ry in folhas:
        elementos.append(
            f'<ellipse cx="{fx}" cy="{fy}" rx="{rx}" ry="{ry}" '
            f'fill="#2d8a56" transform="rotate({ang} {fx} {fy})" opacity="0.92" />'
        )

    # Caules convergindo para o embrulho
    for cx, cy, raio, _ in flores:
        ctrl_x = (cx + centro_base_x) / 2 + rng.uniform(-18, 18)
        ctrl_y = (cy + centro_base_y) / 2
        elementos.append(
            f'<path d="M {cx} {cy + raio * 0.5} Q {ctrl_x:.1f} {ctrl_y:.1f} '
            f'{centro_base_x} {centro_base_y + 10}" '
            f'fill="none" stroke="#256f45" stroke-width="7" stroke-linecap="round" />'
        )

    # Flores em camadas (pétalas + miolo)
    for cx, cy, raio, rot in flores:
        cor_externa, cor_interna, cor_miolo = rng.choice(paletas)
        petalas_svg: list[str] = []

        for i in range(6):
            angulo = rot + i * 60
            rad = math.radians(angulo)
            px = cx + math.cos(rad) * (raio * 0.58)
            py = cy + math.sin(rad) * (raio * 0.58)
            petalas_svg.append(
                f'<ellipse cx="{px:.1f}" cy="{py:.1f}" '
                f'rx="{raio * 0.52:.1f}" ry="{raio * 0.30:.1f}" '
                f'fill="{cor_externa}" transform="rotate({angulo:.1f} {px:.1f} {py:.1f})" />'
            )
            ix = cx + math.cos(rad) * (raio * 0.34)
            iy = cy + math.sin(rad) * (raio * 0.34)
            petalas_svg.append(
                f'<ellipse cx="{ix:.1f}" cy="{iy:.1f}" '
                f'rx="{raio * 0.30:.1f}" ry="{raio * 0.18:.1f}" '
                f'fill="{cor_interna}" transform="rotate({angulo:.1f} {ix:.1f} {iy:.1f})" />'
            )

        elementos.append("<g>" + "".join(petalas_svg) + f'<circle cx="{cx}" cy="{cy}" r="{raio * 0.24:.1f}" fill="{cor_miolo}" /></g>')

    # Embrulho de papel craft
    elementos.append(
        '<polygon points="215,365 505,365 435,625 285,625" '
        'fill="#e6ccb2" stroke="#c7a582" stroke-width="3" />'
    )
    # Dobra frontal do papel
    elementos.append(
        '<polygon points="215,365 360,445 505,365 492,395 360,472 228,395" '
        'fill="#f3dec8" />'
    )
    # Fita e laço
    elementos.append(
        '<rect x="276" y="458" width="168" height="24" rx="6" fill="#d90452" />'
    )
    elementos.append(
        '<path d="M 360 470 C 330 442, 305 452, 325 474 C 305 494, 332 504, 360 470 Z" fill="#ff2a78" />'
        '<path d="M 360 470 C 390 442, 415 452, 395 474 C 415 494, 388 504, 360 470 Z" fill="#ff2a78" />'
        '<circle cx="360" cy="470" r="11" fill="#a8003e" />'
    )

    # Texto no embrulho
    texto_seguro = (
        mensagem.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )
    elementos.append(
        f'<text x="360" y="545" text-anchor="middle" '
        f'font-family="Georgia, serif" font-size="22" fill="#6b4e35">{texto_seguro}</text>'
    )

    corpo = "\n    ".join(elementos)
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8" />
  <title>Buquê</title>
  <style>
    body {{
      margin: 0;
      min-height: 100vh;
      display: grid;
      place-items: center;
      background: radial-gradient(circle at top, #fff5f8, #f3efe9);
    }}
    svg {{
      width: min(92vw, 720px);
      height: auto;
      filter: drop-shadow(0 18px 40px rgba(0, 0, 0, 0.12));
    }}
  </style>
</head>
<body>
  <svg viewBox="0 0 720 680" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Buquê de flores">
    {corpo}
  </svg>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Gera um arquivo HTML com um buquê em SVG.")
    parser.add_argument("-o", "--output", default="buque.html", help="Caminho do HTML de saída.")
    parser.add_argument("--seed", type=int, default=42, help="Semente das cores/caules.")
    parser.add_argument("--mensagem", default="Com carinho", help="Texto no embrulho.")
    parser.add_argument("--abrir", action="store_true", help="Abre o arquivo no navegador.")
    args = parser.parse_args()

    destino = Path(args.output)
    destino.write_text(gerar_svg(seed=args.seed, mensagem=args.mensagem), encoding="utf-8")
    print(f"Buquê gerado em: {destino.resolve()}")

    if args.abrir:
        webbrowser.open(destino.resolve().as_uri())


if __name__ == "__main__":
    main()
