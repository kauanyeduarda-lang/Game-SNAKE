#!/usr/bin/env python3
"""Gera um buquê de flores colorido no terminal usando apenas a biblioteca padrão."""

from __future__ import annotations

import argparse
import math
import os
import random
import sys
from dataclasses import dataclass


@dataclass(frozen=True)
class Paleta:
    reset: str
    verde: str
    caule: str
    papel: str
    fita: str
    flores: tuple[str, ...]


PALETA_ANSI = Paleta(
    reset="\033[0m",
    verde="\033[38;5;35m",
    caule="\033[38;5;28m",
    papel="\033[38;5;223m",
    fita="\033[38;5;161m",
    flores=(
        "\033[38;5;197m",  # rosa choque
        "\033[38;5;211m",  # rosa claro
        "\033[38;5;220m",  # amarelo
        "\033[38;5;141m",  # lavanda
        "\033[38;5;203m",  # coral
    ),
)

PALETA_SEM_COR = Paleta(
    reset="",
    verde="",
    caule="",
    papel="",
    fita="",
    flores=("",),
)


def suporta_cores() -> bool:
    if os.getenv("NO_COLOR"):
        return False
    return sys.stdout.isatty()


def flor_ascii(petala: str, miolo: str) -> list[str]:
    return [
        f" {petala}{petala}{petala} ",
        f"{petala}{miolo}{petala}{petala}",
        f" {petala}{petala}{petala} ",
    ]


def montar_buque(seed: int | None = None, usar_cor: bool = True) -> str:
    rng = random.Random(seed)
    p = PALETA_ANSI if usar_cor else PALETA_SEM_COR

    config_flores = [
        ("@", "#"),
        ("*", "o"),
        ("o", "."),
        ("(", "*"),
    ]

    # 5 flores dispostas em arco (x_centro, y_topo)
    posicoes = [
        (16, 4),
        (26, 2),
        (36, 1),
        (46, 2),
        (56, 4),
    ]

    largura = 78
    altura_copa = 12
    canvas: list[list[str]] = [[" " for _ in range(largura)] for _ in range(altura_copa)]

    # Folhagem de fundo
    folhas_coords = [
        (12, 8, "/"), (13, 9, "/"), (14, 10, "("),
        (21, 7, "\\"), (22, 8, ")"), (23, 9, "\\"),
        (31, 6, "/"), (32, 7, "("), (33, 8, "/"),
        (45, 6, "\\"), (46, 7, ")"), (47, 8, "\\"),
        (58, 7, "/"), (59, 8, "("), (60, 9, "/"),
        (64, 8, "\\"), (65, 9, ")"), (66, 10, "\\"),
    ]
    for x, y, ch in folhas_coords:
        if 0 <= y < altura_copa and 0 <= x < largura:
            canvas[y][x] = f"{p.verde}{ch}{p.reset}"

    # Desenha cada flor
    for cx, cy in posicoes:
        petala, miolo = rng.choice(config_flores)
        cor = rng.choice(p.flores)
        linhas_flor = flor_ascii(petala, miolo)

        for dy, linha in enumerate(linhas_flor):
            for dx, ch in enumerate(linha):
                x = cx - 2 + dx
                y = cy + dy
                if ch != " " and 0 <= y < altura_copa and 0 <= x < largura:
                    canvas[y][x] = f"{cor}{ch}{p.reset}"

    linhas_saida: list[str] = ["".join(row).rstrip() for row in canvas]

    # Caules convergindo para o centro do embrulho
    centro_x = 39
    altura_caules = 6
    for i in range(altura_caules):
        linha_caules = [" " for _ in range(largura)]
        for cx, cy in posicoes:
            y_base = cy + 3
            t = (i + 1) / altura_caules
            x = round(cx + (centro_x - cx) * t + math.sin(t * math.pi + cx) * 0.6)
            if 0 <= x < largura:
                linha_caules[x] = f"{p.caule}|{p.reset}"
        linhas_saida.append("".join(linha_caules).rstrip())

    # Embrulho de papel craft + fita
    embrulho = [
        (24, f"{p.papel}\\________________________________/"),
        (25, f" \\  {p.fita}~~~~~~~~~~~~~~~~~~~~~~~~~~{p.papel}  /"),
        (26, f"  \\  {p.fita}(  com carinho pra voce  ){p.papel} /"),
        (27, f"   \\  {p.fita}~~~~~~~~~~~~~~~~~~~~~~{p.papel}  /"),
        (28, "    \\                              /"),
        (29, "     \\                            /"),
        (30, "      \\                          /"),
        (31, "       \\________________________/"),
    ]

    for _, parte in embrulho:
        # Alinha o embrulho ao centro
        pad = " " * max(0, centro_x - 18)
        linhas_saida.append(f"{pad}{parte}{p.reset}")

    return "\n".join(linhas_saida)


def main() -> None:
    parser = argparse.ArgumentParser(description="Exibe um buquê ASCII no terminal.")
    parser.add_argument("--seed", type=int, default=None, help="Semente para reproduzir o buquê.")
    parser.add_argument("--no-color", action="store_true", help="Desativa cores ANSI.")
    args = parser.parse_args()

    usar_cor = suporta_cores() and not args.no_color
    print(montar_buque(seed=args.seed, usar_cor=usar_cor))


if __name__ == "__main__":
    main()
