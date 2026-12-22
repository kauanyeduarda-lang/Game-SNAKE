import math


def buque_ascii() -> str:
    petalas = ["@", "*", "o", "+", "#"]
    linhas = []
    raio = 6

    for y in range(-raio, raio + 1):
        chars = []
        for x in range(-raio * 2, raio * 2 + 1):
            nx = x / (raio * 1.9)
            ny = y / (raio * 1.0)
            # Elipse levemente mais larga em cima (formato de buquê)
            fator_y = 1.15 if ny < 0 else 0.9
            if (nx * nx) + ((ny / fator_y) ** 2) <= 1.0:
                idx = abs(x * 3 + y * 5) % len(petalas)
                chars.append("0" if (x == 0 and y == 0) else petalas[idx])
            else:
                chars.append(" ")
        linha = "".join(chars).rstrip()
        if linha:
            linhas.append(linha)

    centro = max((len(l) for l in linhas), default=24) // 2
    caules = [
        "  \\  |  /  ",
        "   \\ | /   ",
        "    \\|/    ",
        "   [===]   ",
        "    / \\    ",
        "   /   \\   ",
    ]
    for c in caules:
        linhas.append(" " * max(0, centro - len(c) // 2) + c)

    return "\n".join(linhas)


if __name__ == "__main__":
    print("bouquet = [flor for flor in 'NOS_BOSQUES']\n")
    print(buque_ascii())
