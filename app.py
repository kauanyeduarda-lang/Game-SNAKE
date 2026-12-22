from __future__ import annotations

import math
import time
from dataclasses import dataclass


@dataclass(frozen=True)
class Flor:
    nome: str
    cor_ansi: str
    corola: str


RESET = "\033[0m"
BUQUE: tuple[Flor, ...] = (
    Flor("Rosa", "\033[95m", "@"),
    Flor("Lírio", "\033[96m", "*"),
    Flor("Tulipa", "\033[91m", "o"),
    Flor("Jasmim", "\033[97m", "+"),
)


def gerar_buque(pulso: float = 0.0) -> str:
    linhas: list[str] = []
    raio = 6 + int(round(math.sin(pulso) * 0.6))

    # Copa de flores em formato orgânico
    for y in range(-raio, raio + 1):
        linha: list[str] = []
        for x in range(-raio * 2, raio * 2 + 1):
            nx = x / (raio * 1.85)
            ny = y / (raio * 0.95)
            # Forma de coração/buquê suave
            dist = (nx * nx + ny * ny) - 0.18 * (nx * nx) * max(0.0, -ny)
            if dist <= 1.0:
                idx = (abs(x * 7 + y * 13) + int(pulso * 2)) % len(BUQUE)
                flor = BUQUE[idx]
                miolo = "0" if (x + y) % 5 == 0 else flor.corola
                linha.append(f"{flor.cor_ansi}{miolo}{RESET}")
            else:
                linha.append(" ")
        linhas.append("".join(linha).rstrip())

    # Folhagem e caules convergindo para o laço
    largura = max(len(l) for l in linhas) if linhas else 24
    centro = largura // 2
    caules = [
        ("  \\  |  /  ", "\033[92m"),
        ("   \\ | /   ", "\033[32m"),
        ("    \\|/    ", "\033[92m"),
        ("   [===]   ", "\033[93m"),  # fita/laço
        ("    / \\    ", "\033[32m"),
        ("   /   \\   ", "\033[32m"),
    ]
    for desenho, cor in caules:
        pad = max(0, centro - len(desenho) // 2)
        linhas.append(" " * pad + f"{cor}{desenho}{RESET}")

    return "\n".join(linhas)


def main() -> None:
    print("bouquet = [flor for flor in 'NOS_BOSQUES']\n")
    try:
        for frame in range(18):
            if frame > 0:
                print("\033[H\033[J", end="")
            print(gerar_buque(pulso=frame * 0.45))
            time.sleep(0.18)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
