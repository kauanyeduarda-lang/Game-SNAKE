import base64
import io
import math
import os
import random
import time
from dataclasses import dataclass, field

from PIL import Image
import pygame
import streamlit as st
import streamlit.components.v1 as components

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

st.set_page_config(
    page_title="Xadrez 3D Personalizado do Gato",
    page_icon="🐱",
    layout="centered",
)

CANVAS_W = 540
CANVAS_H = 640
TOP_HUD_H = 78
BOT_HUD_H = 74
STATE_KEY = "xadrez_3d_cenario_v1"

CORES_GATO = {
    "Laranja": {"corpo": (245, 145, 45), "sombra": (188, 92, 18), "orelha": (255, 180, 98)},
    "Preto": {"corpo": (34, 34, 42), "sombra": (14, 14, 20), "orelha": (68, 58, 76)},
    "Branco": {"corpo": (250, 252, 255), "sombra": (195, 206, 222), "orelha": (255, 182, 198)},
    "Cinza": {"corpo": (142, 150, 165), "sombra": (96, 104, 118), "orelha": (215, 165, 175)},
    "Calico (Preto/Laranja/Branco)": {"corpo": (248, 248, 250), "sombra": (32, 32, 38), "orelha": (240, 130, 38)},
    "Siamês": {"corpo": (236, 218, 192), "sombra": (78, 56, 44), "orelha": (78, 56, 44)},
    "Caramelo": {"corpo": (214, 132, 68), "sombra": (158, 88, 38), "orelha": (232, 162, 104)},
    "Rajado": {"corpo": (176, 136, 96), "sombra": (112, 82, 54), "orelha": (214, 168, 122)},
}

ROUPAS_GATO = [
    "Nenhuma",
    "Camiseta Espacial",
    "Moletom Doce",
    "Jaleco de Laboratório",
    "Jaqueta Nuvem",
    "Capa Real",
    "Colete Aventureiro",
]

ACESSORIOS_GATO = [
    "Nenhum",
    "Laço Vermelho",
    "Boné Azul",
    "Óculos Galácticos",
    "Coroa Dourada",
    "Fones Neon",
    "Bochechas Fofas",
]

BOTS_GATO = {
    "Sahur": {"cor": (245, 145, 45), "sombra": (188, 92, 18), "orelha": (255, 180, 98), "desc": "gato laranja"},
    "Amora": {"cor": (34, 34, 42), "sombra": (14, 14, 20), "orelha": (68, 58, 76), "desc": "gato preto"},
    "Romeu": {"cor": (250, 252, 255), "sombra": (195, 206, 222), "orelha": (255, 182, 198), "desc": "gato branco"},
}

TEMAS = {
    "Universo": {
        "bg": (10, 14, 38),
        "luz": (130, 210, 255),
        "clara": (198, 214, 255),
        "escura": (54, 64, 130),
        "destaque": (120, 230, 255),
    },
    "Doceria": {
        "bg": (255, 214, 234),
        "luz": (255, 245, 250),
        "clara": (255, 248, 252),
        "escura": (232, 124, 168),
        "destaque": (255, 190, 48),
    },
    "Rick and Morty": {
        "bg": (14, 42, 38),
        "luz": (135, 255, 95),
        "clara": (184, 248, 178),
        "escura": (32, 102, 72),
        "destaque": (125, 255, 78),
    },
    "Nuvens": {
        "bg": (126, 194, 246),
        "luz": (255, 252, 235),
        "clara": (248, 252, 255),
        "escura": (122, 172, 222),
        "destaque": (255, 222, 85),
    },
}

PALETAS_TABULEIRO = {
    "Padrão do Tema": None,
    "Madeira 3D": ((240, 214, 172), (146, 94, 52), (255, 224, 75)),
    "Esmeralda 3D": ((236, 246, 238), (58, 145, 92), (255, 235, 85)),
    "Pastel 3D": ((255, 242, 248), (156, 112, 188), (255, 220, 95)),
}

ESTILOS_PECAS = ["Clássico 3D", "Marfim & Obsidiana", "Pastel Real 3D"]

VALOR_PECA = {"P": 1, "N": 3, "B": 3, "R": 5, "Q": 9, "K": 100}
NOME_PECA = {"P": "Peão", "R": "Torre", "N": "Cavalo", "B": "Bispo", "Q": "Rainha", "K": "Rei"}


def tabuleiro_inicial() -> list[list[tuple[str, str] | None]]:
    back = ["R", "N", "B", "Q", "K", "B", "N", "R"]
    board: list[list[tuple[str, str] | None]] = [[None for _ in range(8)] for _ in range(8)]
    for c, p in enumerate(back):
        board[0][c] = ("b", p)
        board[1][c] = ("b", "P")
        board[6][c] = ("w", "P")
        board[7][c] = ("w", p)
    return board


@dataclass
class EstadoApp:
    # Etapas: galatico -> personalizar -> nome -> modo_tema -> jogo
    etapa: str = "galatico"
    cat_cor: str = "Laranja"
    cat_roupa: str = "Nenhuma"
    cat_acessorio: str = "Nenhum"
    nome_jogador: str = "Jogador"
    modo_jogo: str = "Jogar com bot"  # Jogar com bot | Jogar sozinho
    bot_escolhido: str = "Sahur"  # Sahur | Amora | Romeu
    tema: str = "Universo"
    tema_tabuleiro: str = "Padrão do Tema"
    estilo_pecas: str = "Clássico 3D"
    musica_ativa: bool = True

    # Jogo e câmera 3D
    turno: str = "w"
    board: list[list[tuple[str, str] | None]] = field(default_factory=tabuleiro_inicial)
    selecionada: tuple[int, int] | None = None
    cursor_3d: tuple[int, int] = (6, 4)
    cam_r: float = 4.0
    cam_c: float = 4.0
    efeito_casa: tuple[int, int, float] | None = None  # (r, c, timestamp)
    ultimo_destino: tuple[int, int] | None = None
    pts_w: int = 0
    pts_b: int = 0
    mensagem: str = "Sua vez! Mova a primeira peça."
    vencedor: str | None = None
    fim_de_jogo: bool = False


def obter_estado() -> EstadoApp:
    if STATE_KEY not in st.session_state:
        st.session_state[STATE_KEY] = EstadoApp()
    return st.session_state[STATE_KEY]


def iniciar_partida(estado: EstadoApp) -> None:
    estado.etapa = "jogo"
    estado.turno = "w"
    estado.board = tabuleiro_inicial()
    estado.selecionada = None
    estado.cursor_3d = (6, 4)
    estado.cam_r = 4.0
    estado.cam_c = 4.0
    estado.efeito_casa = None
    estado.ultimo_destino = None
    estado.pts_w = 0
    estado.pts_b = 0
    estado.vencedor = None
    estado.fim_de_jogo = False
    estado.mensagem = f"{estado.nome_jogador} começa! Mova a primeira peça."


def reiniciar_tudo() -> None:
    st.session_state[STATE_KEY] = EstadoApp(etapa="galatico")


def atualizar_camera_3d(estado: EstadoApp) -> None:
    alvo_r, alvo_c = 4.0, 4.0
    if estado.selecionada is not None:
        alvo_r = estado.selecionada[0] + 0.5
        alvo_c = estado.selecionada[1] + 0.5
    elif estado.ultimo_destino is not None:
        alvo_r = estado.ultimo_destino[0] + 0.5
        alvo_c = estado.ultimo_destino[1] + 0.5
    else:
        alvo_r = estado.cursor_3d[0] + 0.5
        alvo_c = estado.cursor_3d[1] + 0.5

    estado.cam_r += (alvo_r - estado.cam_r) * 0.35
    estado.cam_c += (alvo_c - estado.cam_c) * 0.35


def mover_direcao_3d(estado: EstadoApp, dr: int, dc: int) -> None:
    nr = max(0, min(7, estado.cursor_3d[0] + dr))
    nc = max(0, min(7, estado.cursor_3d[1] + dc))
    estado.cursor_3d = (nr, nc)
    estado.cam_r += (nr + 0.5 - estado.cam_r) * 0.6
    estado.cam_c += (nc + 0.5 - estado.cam_c) * 0.6
    cols = "abcdefgh"
    estado.mensagem = f"Câmera em {cols[nc]}{8 - nr} — toque na casa para selecionar/mover."


def dentro_tabuleiro(r: int, c: int) -> bool:
    return 0 <= r < 8 and 0 <= c < 8


def caminho_livre(board: list[list[tuple[str, str] | None]], r1: int, c1: int, r2: int, c2: int) -> bool:
    dr = r2 - r1
    dc = c2 - c1
    sr = 0 if dr == 0 else (1 if dr > 0 else -1)
    sc = 0 if dc == 0 else (1 if dc > 0 else -1)
    cr, cc = r1 + sr, c1 + sc
    while (cr, cc) != (r2, c2):
        if board[cr][cc] is not None:
            return False
        cr += sr
        cc += sc
    return True


def explicar_movimento(
    board: list[list[tuple[str, str] | None]], r1: int, c1: int, r2: int, c2: int
) -> tuple[bool, str]:
    if not dentro_tabuleiro(r1, c1) or not dentro_tabuleiro(r2, c2):
        return False, "Casa fora do tabuleiro."
    if (r1, c1) == (r2, c2):
        return False, "Escolha uma casa diferente da origem."
    peca = board[r1][c1]
    if peca is None:
        return False, "Não há peça nessa casa."
    cor, tipo = peca
    alvo = board[r2][c2]
    if alvo is not None and alvo[0] == cor:
        return False, f"O {NOME_PECA[tipo]} não pode capturar uma peça da mesma cor."

    dr = r2 - r1
    dc = c2 - c1
    adr = abs(dr)
    adc = abs(dc)

    if tipo == "P":
        direcao = -1 if cor == "w" else 1
        start_row = 6 if cor == "w" else 1
        if dc == 0 and dr == direcao and alvo is None:
            return True, ""
        if dc == 0 and r1 == start_row and dr == 2 * direcao and alvo is None:
            if board[r1 + direcao][c1] is None:
                return True, ""
            return False, "O Peão não pode pular outra peça no avanço duplo."
        if adc == 1 and dr == direcao and alvo is not None and alvo[0] != cor:
            return True, ""
        return False, "O Peão anda 1 casa à frente (ou 2 no início) e captura na diagonal."

    if tipo == "R":
        if (dr == 0 or dc == 0) and caminho_livre(board, r1, c1, r2, c2):
            return True, ""
        return False, "A Torre move-se em linha reta sem peças bloqueando."

    if tipo == "B":
        if adr == adc and caminho_livre(board, r1, c1, r2, c2):
            return True, ""
        return False, "O Bispo move-se apenas nas diagonais livres."

    if tipo == "N":
        if (adr == 2 and adc == 1) or (adr == 1 and adc == 2):
            return True, ""
        return False, "O Cavalo move-se em formato de 'L'."

    if tipo == "Q":
        if (dr == 0 or dc == 0 or adr == adc) and caminho_livre(board, r1, c1, r2, c2):
            return True, ""
        return False, "A Rainha move-se em linha reta ou diagonal sem bloqueios."

    if tipo == "K":
        if adr <= 1 and adc <= 1:
            return True, ""
        return False, "O Rei move-se apenas 1 casa em qualquer direção."

    return False, "Movimento inválido."


def movimento_valido(board: list[list[tuple[str, str] | None]], r1: int, c1: int, r2: int, c2: int) -> bool:
    ok, _ = explicar_movimento(board, r1, c1, r2, c2)
    return ok


def listar_lances(board: list[list[tuple[str, str] | None]], cor: str) -> list[tuple[int, int, int, int]]:
    lances = []
    for r1 in range(8):
        for c1 in range(8):
            p = board[r1][c1]
            if p and p[0] == cor:
                for r2 in range(8):
                    for c2 in range(8):
                        if movimento_valido(board, r1, c1, r2, c2):
                            lances.append((r1, c1, r2, c2))
    return lances


def aplicar_lance(estado: EstadoApp, r1: int, c1: int, r2: int, c2: int) -> None:
    peca = estado.board[r1][c1]
    if peca is None:
        return
    cor, tipo = peca
    capturada = estado.board[r2][c2]

    if capturada is not None:
        pts = VALOR_PECA.get(capturada[1], 1)
        if cor == "w":
            estado.pts_w += pts
        else:
            estado.pts_b += pts

    novo_tipo = tipo
    if tipo == "P" and ((cor == "w" and r2 == 0) or (cor == "b" and r2 == 7)):
        novo_tipo = "Q"

    estado.board[r2][c2] = (cor, novo_tipo)
    estado.board[r1][c1] = None
    estado.selecionada = None
    estado.cursor_3d = (r2, c2)
    estado.ultimo_destino = (r2, c2)
    estado.efeito_casa = (r2, c2, time.time())

    cols = "abcdefgh"
    nome_lado_b = estado.bot_escolhido if estado.modo_jogo == "Jogar com bot" else "Lado Preto"
    quem = estado.nome_jogador if cor == "w" else nome_lado_b
    estado.mensagem = f"{quem}: {NOME_PECA[novo_tipo]} {cols[c1]}{8-r1} → {cols[c2]}{8-r2}"

    if capturada is not None and capturada[1] == "K":
        estado.fim_de_jogo = True
        estado.vencedor = quem
        estado.mensagem = f"{quem} capturou o Rei e venceu!"
        return

    prox = "b" if cor == "w" else "w"
    if not listar_lances(estado.board, prox):
        estado.fim_de_jogo = True
        estado.vencedor = quem
        estado.mensagem = f"Vitória de {quem}!"
        return

    estado.turno = prox


def lance_bot(estado: EstadoApp) -> None:
    if estado.fim_de_jogo or estado.modo_jogo != "Jogar com bot" or estado.turno != "b":
        return
    lances = listar_lances(estado.board, "b")
    if not lances:
        estado.fim_de_jogo = True
        estado.vencedor = estado.nome_jogador
        return

    melhores = []
    maior = -1
    for r1, c1, r2, c2 in lances:
        alvo = estado.board[r2][c2]
        val = VALOR_PECA.get(alvo[1], 0) if alvo else 0
        if val > maior:
            maior = val
            melhores = [(r1, c1, r2, c2)]
        elif val == maior:
            melhores.append((r1, c1, r2, c2))

    r1, c1, r2, c2 = random.choice(melhores)
    aplicar_lance(estado, r1, c1, r2, c2)


def ao_tocar_casa(estado: EstadoApp, r_alvo: int, c_alvo: int) -> None:
    if estado.fim_de_jogo or not dentro_tabuleiro(r_alvo, c_alvo):
        return
    estado.cursor_3d = (r_alvo, c_alvo)
    if estado.modo_jogo == "Jogar com bot" and estado.turno != "w":
        return

    cols = "abcdefgh"
    coord = f"{cols[c_alvo]}{8 - r_alvo}"
    peca = estado.board[r_alvo][c_alvo]

    if estado.selecionada is None:
        if peca is not None and peca[0] == estado.turno:
            estado.selecionada = (r_alvo, c_alvo)
            estado.efeito_casa = (r_alvo, c_alvo, time.time())
            estado.mensagem = f"Selecionado {NOME_PECA[peca[1]]} em {coord}. Toque no destino."
        else:
            estado.mensagem = f"Toque em uma peça da vez ({'Jogador' if estado.turno == 'w' else 'Lado Preto'})."
    else:
        r1, c1 = estado.selecionada
        if (r1, c1) == (r_alvo, c_alvo):
            estado.selecionada = None
            estado.mensagem = f"Seleção de {coord} cancelada."
        elif peca is not None and peca[0] == estado.turno:
            estado.selecionada = (r_alvo, c_alvo)
            estado.efeito_casa = (r_alvo, c_alvo, time.time())
            estado.mensagem = f"Trocou para {NOME_PECA[peca[1]]} em {coord}."
        else:
            ok, erro = explicar_movimento(estado.board, r1, c1, r_alvo, c_alvo)
            if ok:
                aplicar_lance(estado, r1, c1, r_alvo, c_alvo)
                if estado.modo_jogo == "Jogar com bot" and estado.turno == "b" and not estado.fim_de_jogo:
                    lance_bot(estado)
            else:
                estado.mensagem = f"Inválido: {erro}"


def ponte_audio_e_teclado(musica_ativa: bool) -> None:
    components.html(
        f"""
        <script>
        (function() {{
            const parentWin = window.parent;
            const ativa = {str(musica_ativa).lower()};

            if (!parentWin.__xadrez3DCenarioAudio) {{
                const AudioCtx = parentWin.AudioContext || parentWin.webkitAudioContext;
                if (AudioCtx) {{
                    const ctx = new AudioCtx();
                    const notas = [
                        523, 659, 784, 659, 880, 784, 659, 587,
                        523, 587, 659, 784, 659, 587, 523, 392
                    ];
                    let idx = 0;
                    const timer = setInterval(() => {{
                        if (!parentWin.__xadrez3DCenarioAudio || !parentWin.__xadrez3DCenarioAudio.ativa) return;
                        if (ctx.state === 'suspended') {{
                            ctx.resume().catch(() => {{}});
                        }}
                        const freq = notas[idx % notas.length];
                        idx++;
                        const osc = ctx.createOscillator();
                        const gain = ctx.createGain();
                        osc.type = 'triangle';
                        osc.frequency.setValueAtTime(freq, ctx.currentTime);
                        gain.gain.setValueAtTime(0.035, ctx.currentTime);
                        gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.16);
                        osc.connect(gain);
                        gain.connect(ctx.destination);
                        osc.start();
                        osc.stop(ctx.currentTime + 0.17);
                    }}, 210);
                    parentWin.__xadrez3DCenarioAudio = {{ ctx, timer, ativa }};
                }}
            }} else {{
                parentWin.__xadrez3DCenarioAudio.ativa = ativa;
            }}
        }})();
        </script>
        """,
        height=0,
    )


def processar_query(estado: EstadoApp) -> None:
    raw_casa = st.query_params.get("casa")
    if raw_casa and estado.etapa == "jogo":
        partes = str(raw_casa).split("_")
        if len(partes) >= 2 and partes[0].isdigit() and partes[1].isdigit():
            ao_tocar_casa(estado, int(partes[0]), int(partes[1]))
            st.query_params.clear()


def desenhar_gato_personagem(
    surf: pygame.Surface,
    x: int,
    y: int,
    corpo: tuple[int, int, int],
    sombra: tuple[int, int, int],
    orelha: tuple[int, int, int],
    roupa: str = "Nenhuma",
    acessorio: str = "Nenhum",
    galatico: bool = False,
    t: float = 0.0,
) -> None:
    if galatico:
        aura_r = 28 + int(3 * math.sin(t * 4.0))
        pygame.draw.circle(surf, (130, 70, 245), (x, y - 10), aura_r, 2)
        pygame.draw.ellipse(surf, (95, 235, 255), (x - 32, y - 22, 64, 14), 2)

    pygame.draw.ellipse(surf, (8, 10, 18), (x - 18, y + 10, 36, 10))
    pygame.draw.ellipse(surf, sombra, (x - 16, y - 8, 32, 22))
    pygame.draw.ellipse(surf, corpo, (x - 17, y - 10, 32, 21))

    if roupa == "Camiseta Espacial":
        pygame.draw.rect(surf, (52, 130, 245), (x - 13, y - 6, 26, 13), border_radius=5)
        pygame.draw.circle(surf, (255, 225, 70), (x, y), 3)
    elif roupa == "Moletom Doce":
        pygame.draw.rect(surf, (245, 115, 175), (x - 13, y - 6, 26, 13), border_radius=5)
    elif roupa == "Jaleco de Laboratório":
        pygame.draw.rect(surf, (238, 244, 250), (x - 14, y - 6, 28, 14), border_radius=4)
        pygame.draw.rect(surf, (90, 235, 110), (x - 5, y - 4, 10, 8), border_radius=2)
    elif roupa == "Jaqueta Nuvem":
        pygame.draw.rect(surf, (120, 195, 250), (x - 14, y - 6, 28, 13), border_radius=5)
    elif roupa == "Capa Real":
        pygame.draw.polygon(surf, (195, 38, 62), [(x - 16, y - 6), (x + 16, y - 6), (x + 20, y + 10), (x - 20, y + 10)])
    elif roupa == "Colete Aventureiro":
        pygame.draw.rect(surf, (156, 104, 52), (x - 13, y - 6, 26, 13), border_radius=4)

    pygame.draw.circle(surf, sombra, (x + 1, y - 14), 13)
    pygame.draw.circle(surf, corpo, (x, y - 16), 13)
    pygame.draw.polygon(surf, orelha, [(x - 10, y - 23), (x - 13, y - 34), (x - 3, y - 27)])
    pygame.draw.polygon(surf, orelha, [(x + 10, y - 23), (x + 13, y - 34), (x + 3, y - 27)])

    olho_cor = (120, 255, 140) if galatico else (20, 20, 26)
    pygame.draw.circle(surf, olho_cor, (x - 4, y - 17), 2)
    pygame.draw.circle(surf, olho_cor, (x + 4, y - 17), 2)

    if acessorio == "Laço Vermelho":
        pygame.draw.polygon(surf, (235, 45, 70), [(x, y - 28), (x - 7, y - 33), (x - 7, y - 23)])
        pygame.draw.polygon(surf, (235, 45, 70), [(x, y - 28), (x + 7, y - 33), (x + 7, y - 23)])
        pygame.draw.circle(surf, (255, 215, 80), (x, y - 28), 3)
    elif acessorio == "Boné Azul":
        pygame.draw.rect(surf, (45, 115, 235), (x - 10, y - 31, 20, 6), border_radius=3)
        pygame.draw.line(surf, (45, 115, 235), (x + 4, y - 27), (x + 15, y - 27), 3)
    elif acessorio == "Óculos Galácticos":
        pygame.draw.rect(surf, (255, 85, 210), (x - 10, y - 20, 8, 6), border_radius=2)
        pygame.draw.rect(surf, (85, 235, 255), (x + 2, y - 20, 8, 6), border_radius=2)
        pygame.draw.line(surf, (255, 255, 255), (x - 2, y - 17), (x + 2, y - 17), 2)
    elif acessorio == "Coroa Dourada":
        pygame.draw.polygon(surf, (255, 210, 55), [(x - 9, y - 27), (x - 9, y - 35), (x - 4, y - 30), (x, y - 36), (x + 4, y - 30), (x + 9, y - 35), (x + 9, y - 27)])
    elif acessorio == "Fones Neon":
        pygame.draw.circle(surf, (65, 245, 195), (x - 13, y - 16), 4)
        pygame.draw.circle(surf, (65, 245, 195), (x + 13, y - 16), 4)
    elif acessorio == "Bochechas Fofas":
        pygame.draw.circle(surf, (255, 110, 145), (x - 7, y - 12), 3)
        pygame.draw.circle(surf, (255, 110, 145), (x + 7, y - 12), 3)


def renderizar_preview_gato(
    corpo: tuple[int, int, int],
    sombra: tuple[int, int, int],
    orelha: tuple[int, int, int],
    roupa: str = "Nenhuma",
    acessorio: str = "Nenhum",
    galatico: bool = False,
) -> Image.Image:
    pygame.init()
    w, h = 220, 180
    surf = pygame.Surface((w, h))
    surf.fill((22, 24, 38) if galatico else (30, 34, 48))
    if galatico:
        rng = random.Random(5)
        for _ in range(25):
            pygame.draw.circle(surf, (200, 220, 255), (rng.randint(0, w - 1), rng.randint(0, h - 1)), 1)
    desenhar_gato_personagem(surf, w // 2, h // 2 + 16, corpo, sombra, orelha, roupa, acessorio, galatico, time.time())
    return Image.frombytes("RGB", (w, h), pygame.image.tostring(surf, "RGB"))


# --- CENÁRIO 3D COM CÂMERA DINÂMICA, ILUMINAÇÃO E EFEITOS ---
TILE_W = 50.0
TILE_H = 23.0
TILE_DEPTH = 10.0
ORIGIN_X = CANVAS_W // 2
ORIGIN_Y = TOP_HUD_H + 62


def proj_3d(r: float, c: float, z: float = 0.0, cam_r: float = 4.0, cam_c: float = 4.0) -> tuple[int, int]:
    # Parallax suave de câmera acompanhando o foco no tabuleiro
    off_c = (4.0 - cam_c) * 2.2
    off_r = (4.0 - cam_r) * 1.4
    sx = ORIGIN_X + (c - r) * (TILE_W * 0.5) + off_c
    sy = ORIGIN_Y + (c + r) * (TILE_H * 0.5) - z + off_r
    return int(round(sx)), int(round(sy))


def desenhar_peca_3d(
    surf: pygame.Surface,
    r: int,
    c: int,
    cor_p: str,
    tipo_p: str,
    estilo: str,
    cam_r: float,
    cam_c: float,
    elevada: bool = False,
    t: float = 0.0,
) -> None:
    pulso = 3.0 * math.sin(t * 7.0) if elevada else 0.0
    z_base = (9.0 if elevada else 2.0) + pulso
    cx, cy = proj_3d(r + 0.5, c + 0.5, z_base, cam_r, cam_c)
    _, sy_chao = proj_3d(r + 0.5, c + 0.5, 0.0, cam_r, cam_c)

    if estilo == "Marfim & Obsidiana":
        fill = (255, 252, 245) if cor_p == "w" else (24, 24, 32)
        lado = (205, 200, 190) if cor_p == "w" else (12, 12, 18)
        borda = (20, 20, 26) if cor_p == "w" else (245, 242, 235)
    elif estilo == "Pastel Real 3D":
        fill = (255, 240, 248) if cor_p == "w" else (122, 68, 148)
        lado = (225, 195, 215) if cor_p == "w" else (82, 42, 104)
        borda = (85, 45, 105) if cor_p == "w" else (255, 235, 248)
    else:
        fill = (252, 248, 238) if cor_p == "w" else (38, 40, 52)
        lado = (205, 198, 184) if cor_p == "w" else (20, 22, 30)
        borda = (22, 22, 28) if cor_p == "w" else (245, 242, 232)

    pygame.draw.ellipse(surf, (8, 10, 18), (cx - 12, sy_chao - 4, 24, 10))
    pygame.draw.ellipse(surf, lado, (cx - 12, cy + 5, 24, 10))
    pygame.draw.ellipse(surf, fill, (cx - 12, cy + 2, 24, 10))
    pygame.draw.ellipse(surf, borda, (cx - 12, cy + 2, 24, 10), 2)

    if tipo_p == "P":
        pygame.draw.polygon(surf, fill, [(cx - 7, cy + 6), (cx - 4, cy - 5), (cx + 4, cy - 5), (cx + 7, cy + 6)])
        pygame.draw.polygon(surf, borda, [(cx - 7, cy + 6), (cx - 4, cy - 5), (cx + 4, cy - 5), (cx + 7, cy + 6)], 2)
        pygame.draw.circle(surf, fill, (cx, cy - 10), 5)
        pygame.draw.circle(surf, borda, (cx, cy - 10), 5, 2)
    elif tipo_p == "R":
        pygame.draw.rect(surf, lado, (cx - 7, cy - 11, 17, 17), border_radius=2)
        pygame.draw.rect(surf, fill, (cx - 9, cy - 12, 17, 17), border_radius=2)
        pygame.draw.rect(surf, borda, (cx - 9, cy - 12, 17, 17), 2, border_radius=2)
    elif tipo_p == "N":
        pts = [(cx - 8, cy + 6), (cx - 7, cy - 7), (cx - 1, cy - 17), (cx + 8, cy - 13), (cx + 10, cy - 7), (cx + 4, cy - 3), (cx + 7, cy + 6)]
        pygame.draw.polygon(surf, fill, pts)
        pygame.draw.polygon(surf, borda, pts, 2)
    elif tipo_p == "B":
        pts = [(cx - 8, cy + 6), (cx - 5, cy - 12), (cx, cy - 19), (cx + 5, cy - 12), (cx + 8, cy + 6)]
        pygame.draw.polygon(surf, fill, pts)
        pygame.draw.polygon(surf, borda, pts, 2)
    elif tipo_p == "Q":
        pts = [(cx - 9, cy + 6), (cx - 11, cy - 14), (cx - 4, cy - 7), (cx, cy - 20), (cx + 4, cy - 7), (cx + 11, cy - 14), (cx + 9, cy + 6)]
        pygame.draw.polygon(surf, fill, pts)
        pygame.draw.polygon(surf, borda, pts, 2)
    elif tipo_p == "K":
        pts = [(cx - 9, cy + 6), (cx - 7, cy - 13), (cx + 7, cy - 13), (cx + 9, cy + 6)]
        pygame.draw.polygon(surf, fill, pts)
        pygame.draw.polygon(surf, borda, pts, 2)
        pygame.draw.line(surf, (255, 215, 70), (cx, cy - 23), (cx, cy - 13), 3)
        pygame.draw.line(surf, (255, 215, 70), (cx - 4, cy - 18), (cx + 4, cy - 18), 3)

    # Ponto de luz especular 3D
    pygame.draw.circle(surf, (255, 255, 255), (cx - 3, cy - 8), 2)


def desenhar_cenario_3d(surf: pygame.Surface, tema: str, cam_r: float, cam_c: float, t: float) -> None:
    info = TEMAS.get(tema, TEMAS["Universo"])
    surf.fill(info["bg"])
    px = int((4.0 - cam_c) * 4)
    py = int((4.0 - cam_r) * 3)

    if tema == "Universo":
        rng = random.Random(27)
        for i in range(65):
            sx = (rng.randint(0, CANVAS_W - 1) + px) % CANVAS_W
            sy = TOP_HUD_H + ((rng.randint(0, CANVAS_H - TOP_HUD_H - BOT_HUD_H - 1) + py) % (CANVAS_H - TOP_HUD_H - BOT_HUD_H))
            pygame.draw.circle(surf, (205, 225, 255), (sx, sy), rng.choice([1, 2]))
        pygame.draw.circle(surf, (92, 58, 168), (CANVAS_W - 68 + px, TOP_HUD_H + 58 + py), 34)
    elif tema == "Doceria":
        for i in range(8):
            cx = (i * 82 + int(t * 16) + px) % CANVAS_W
            cy = TOP_HUD_H + 30 + (i % 3) * 155
            pygame.draw.circle(surf, (255, 162, 198), (cx, cy), 14)
    elif tema == "Rick and Morty":
        gx = CANVAS_W - 68 + px
        gy = TOP_HUD_H + 56 + py
        pygame.draw.circle(surf, (68, 235, 82), (gx, gy), 32, 4)
        pygame.draw.circle(surf, (175, 255, 130), (gx, gy), 18, 2)
    elif tema == "Nuvens":
        for i in range(4):
            nx = int((i * 155 - t * 22 + px) % (CANVAS_W + 120)) - 60
            ny = TOP_HUD_H + 36 + (i % 2) * 48 + py
            pygame.draw.circle(surf, (255, 255, 255), (nx, ny), 18)
            pygame.draw.circle(surf, (255, 255, 255), (nx + 16, ny - 5), 22)
            pygame.draw.circle(surf, (255, 255, 255), (nx + 34, ny), 16)


def obter_cores_tab(estado: EstadoApp) -> tuple[tuple[int, int, int], tuple[int, int, int], tuple[int, int, int]]:
    over = PALETAS_TABULEIRO.get(estado.tema_tabuleiro)
    if over is not None:
        return over
    t = TEMAS.get(estado.tema, TEMAS["Universo"])
    return t["clara"], t["escura"], t["destaque"]


def renderizar_cena_3d(estado: EstadoApp) -> Image.Image:
    pygame.init()
    atualizar_camera_3d(estado)
    agora = time.time()

    surf = pygame.Surface((CANVAS_W, CANVAS_H))
    desenhar_cenario_3d(surf, estado.tema, estado.cam_r, estado.cam_c, agora)

    clara, escura, destaque = obter_cores_tab(estado)
    fonte_hud = pygame.font.SysFont(None, 22)
    fonte_msg = pygame.font.SysFont(None, 20)

    # Faixa superior: Bot escolhido (se modo == Jogar com bot) + Placar
    pygame.draw.rect(surf, (15, 19, 32), (0, 0, CANVAS_W, TOP_HUD_H))
    pygame.draw.line(surf, destaque, (0, TOP_HUD_H - 2), (CANVAS_W, TOP_HUD_H - 2), 2)

    if estado.modo_jogo == "Jogar com bot":
        b_info = BOTS_GATO[estado.bot_escolhido]
        desenhar_gato_personagem(surf, 36, 54, b_info["cor"], b_info["sombra"], b_info["orelha"], "Nenhuma", "Nenhum", t=agora)
        topo_titulo = f"Bot: {estado.bot_escolhido} ({b_info['desc']}) | Pts: {estado.pts_b}"
    else:
        topo_titulo = f"Modo: {estado.modo_jogo} (Lado Preto) | Pts: {estado.pts_b}"

    surf.blit(fonte_hud.render(topo_titulo, True, (255, 255, 255)), (72, 16))
    surf.blit(fonte_msg.render(estado.mensagem[:70], True, destaque), (72, 44))

    # Tabuleiro 3D central com profundidade, iluminação e cursor
    for r in range(8):
        for c in range(8):
            # Gradiente de iluminação 3D (mais claro no topo/esquerda, mais sombreado na base/direita)
            fator_luz = 1.08 - (r + c) * 0.015
            base_topo = clara if (r + c) % 2 == 0 else escura
            cor_topo = tuple(max(0, min(255, int(ch * fator_luz))) for ch in base_topo)
            cor_lado = tuple(max(0, ch - 60) for ch in cor_topo)

            p0 = proj_3d(r, c, 0.0, estado.cam_r, estado.cam_c)
            p1 = proj_3d(r, c + 1, 0.0, estado.cam_r, estado.cam_c)
            p2 = proj_3d(r + 1, c + 1, 0.0, estado.cam_r, estado.cam_c)
            p3 = proj_3d(r + 1, c, 0.0, estado.cam_r, estado.cam_c)

            if r == 7:
                pygame.draw.polygon(surf, cor_lado, [p3, p2, (p2[0], p2[1] + int(TILE_DEPTH)), (p3[0], p3[1] + int(TILE_DEPTH))])
            if c == 7:
                pygame.draw.polygon(surf, cor_lado, [p1, (p1[0], p1[1] + int(TILE_DEPTH)), (p2[0], p2[1] + int(TILE_DEPTH)), p2])

            pygame.draw.polygon(surf, cor_topo, [p0, p1, p2, p3])
            pygame.draw.polygon(surf, (28, 32, 46), [p0, p1, p2, p3], 1)

            if estado.cursor_3d == (r, c):
                pygame.draw.polygon(surf, (255, 255, 255), [p0, p1, p2, p3], 2)

            if estado.selecionada == (r, c):
                pygame.draw.polygon(surf, destaque, [p0, p1, p2, p3], 3)
            elif estado.selecionada is not None:
                sr, sc = estado.selecionada
                if movimento_valido(estado.board, sr, sc, r, c):
                    mx, my = proj_3d(r + 0.5, c + 0.5, 1.0, estado.cam_r, estado.cam_c)
                    pygame.draw.circle(surf, destaque, (mx, my), 5)

            # Efeito visual de brilho/onda na casa recente
            if estado.efeito_casa is not None:
                er, ec, et = estado.efeito_casa
                idade = agora - et
                if er == r and ec == c and idade < 1.2:
                    raio = int(8 + idade * 18)
                    mx, my = proj_3d(r + 0.5, c + 0.5, 2.0, estado.cam_r, estado.cam_c)
                    pygame.draw.circle(surf, destaque, (mx, my), raio, 2)

    for soma in range(15):
        for r in range(8):
            c = soma - r
            if 0 <= c < 8:
                peca = estado.board[r][c]
                if peca is not None:
                    desenhar_peca_3d(
                        surf,
                        r,
                        c,
                        peca[0],
                        peca[1],
                        estado.estilo_pecas,
                        estado.cam_r,
                        estado.cam_c,
                        elevada=(estado.selecionada == (r, c)),
                        t=agora,
                    )

    # Faixa inferior: Gato personalizado do jogador + Placar
    y_bot = CANVAS_H - BOT_HUD_H
    pygame.draw.rect(surf, (15, 19, 32), (0, y_bot, CANVAS_W, BOT_HUD_H))
    pygame.draw.line(surf, destaque, (0, y_bot), (CANVAS_W, y_bot), 2)

    c_info = CORES_GATO[estado.cat_cor]
    desenhar_gato_personagem(
        surf,
        36,
        y_bot + 50,
        c_info["corpo"],
        c_info["sombra"],
        c_info["orelha"],
        estado.cat_roupa,
        estado.cat_acessorio,
        t=agora,
    )
    turno_lbl = "Sua vez!" if estado.turno == "w" else "Aguardando..."
    surf.blit(
        fonte_hud.render(f"Jogador: {estado.nome_jogador} | Pts: {estado.pts_w} | {turno_lbl}", True, (255, 255, 255)),
        (72, y_bot + 16),
    )
    surf.blit(
        fonte_msg.render(f"Cor: {estado.cat_cor} | Roupa: {estado.cat_roupa} | Acessório: {estado.cat_acessorio}", True, (200, 215, 240)),
        (72, y_bot + 44),
    )

    if estado.fim_de_jogo:
        overlay = pygame.Surface((CANVAS_W, CANVAS_H), pygame.SRCALPHA)
        overlay.fill((22, 8, 12, 185))
        surf.blit(overlay, (0, 0))
        f_g = pygame.font.SysFont(None, 46)
        f_p = pygame.font.SysFont(None, 26)
        m1 = f_g.render("FIM DE JOGO", True, (255, 100, 115))
        m2 = f_p.render(f"Vencedor: {estado.vencedor or ''}", True, (255, 235, 130))
        surf.blit(m1, (CANVAS_W // 2 - m1.get_width() // 2, CANVAS_H // 2 - 34))
        surf.blit(m2, (CANVAS_W // 2 - m2.get_width() // 2, CANVAS_H // 2 + 10))

    return Image.frombytes("RGB", (CANVAS_W, CANVAS_H), pygame.image.tostring(surf, "RGB"))


def renderizar_tabuleiro_3d_tocavel(img: Image.Image, cam_r: float, cam_c: float) -> None:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    off_c = (4.0 - cam_c) * 2.2
    off_r = (4.0 - cam_r) * 1.4

    components.html(
        f"""
        <div style="display:flex;justify-content:center;width:100%;">
          <img id="board3D" src="data:image/png;base64,{b64}"
               style="width:100%;max-width:{CANVAS_W}px;aspect-ratio:{CANVAS_W}/{CANVAS_H};cursor:pointer;border-radius:12px;touch-action:manipulation;" />
        </div>
        <script>
        (function() {{
            const img = document.getElementById('board3D');
            if (!img) return;
            const OX = {ORIGIN_X} + {off_c};
            const OY = {ORIGIN_Y} + {off_r};
            const TW = {TILE_W};
            const TH = {TILE_H};

            function toRC(sx, sy) {{
                const dx = sx - OX;
                const dy = sy - OY;
                const u = dx / (TW * 0.5);
                const v = dy / (TH * 0.5);
                const c = (u + v) * 0.5;
                const r = (v - u) * 0.5;
                return [Math.floor(r), Math.floor(c)];
            }}

            img.addEventListener('click', (e) => {{
                const rect = img.getBoundingClientRect();
                const sx = (e.clientX - rect.left) * ({CANVAS_W} / rect.width);
                const sy = (e.clientY - rect.top) * ({CANVAS_H} / rect.height);
                const [row, col] = toRC(sx, sy);
                if (row >= 0 && row < 8 && col >= 0 && col < 8) {{
                    const url = new URL(window.parent.location.href);
                    url.searchParams.set('casa', row + '_' + col + '_' + Date.now());
                    window.parent.history.replaceState({{}}, '', url.toString());
                }}
            }});
        }})();
        </script>
        """,
        height=660,
    )


# --- FLUXO PRINCIPAL STREAMLIT ---
estado = obter_estado()
processar_query(estado)
ponte_audio_e_teclado(estado.musica_ativa)

_, col_som = st.columns([3, 1])
with col_som:
    lbl_som = "🔊 Música: ON" if estado.musica_ativa else "🔇 Música: OFF"
    if st.button(lbl_som, use_container_width=True):
        estado.musica_ativa = not estado.musica_ativa
        st.rerun()

# ETAPA 1: Gato Galáctico Maluco
if estado.etapa == "galatico":
    st.title("🌌 Xadrez 3D Personalizado")
    img_gal = renderizar_preview_gato(
        (155, 85, 255), (90, 42, 185), (120, 240, 255), "Camiseta Espacial", "Óculos Galácticos", galatico=True
    )
    st.image(img_gal, use_container_width=True)
    st.info('💬 **"Olá, humano! que tal personalizar seu xadrex?"**')
    if st.button("➡️ Prosseguir", use_container_width=True, type="primary"):
        estado.etapa = "personalizar"
        st.rerun()

# ETAPA 2: Personalizar Gato do Jogador (começa laranja)
elif estado.etapa == "personalizar":
    st.title("🐱 Personalize seu Gato")
    c_prev, c_ctrl = st.columns([1, 1.3])
    with c_prev:
        c_info = CORES_GATO[estado.cat_cor]
        img_p = renderizar_preview_gato(
            c_info["corpo"], c_info["sombra"], c_info["orelha"], estado.cat_roupa, estado.cat_acessorio
        )
        st.image(img_p, caption=f"Gato {estado.cat_cor}", use_container_width=True)

    with c_ctrl:
        estado.cat_cor = st.selectbox("Cor do gato", list(CORES_GATO.keys()), index=list(CORES_GATO.keys()).index(estado.cat_cor))
        estado.cat_roupa = st.selectbox("Escolher roupa", ROUPAS_GATO, index=ROUPAS_GATO.index(estado.cat_roupa))
        estado.cat_acessorio = st.selectbox("Escolher acessório", ACESSORIOS_GATO, index=ACESSORIOS_GATO.index(estado.cat_acessorio))

    if st.button("Ok", use_container_width=True, type="primary"):
        estado.etapa = "nome"
        st.rerun()

# ETAPA 3: Nome do Jogador
elif estado.etapa == "nome":
    st.title("✍️ Seu Nome")
    c_prev, c_nome = st.columns([1, 1.4])
    with c_prev:
        c_info = CORES_GATO[estado.cat_cor]
        st.image(
            renderizar_preview_gato(c_info["corpo"], c_info["sombra"], c_info["orelha"], estado.cat_roupa, estado.cat_acessorio),
            use_container_width=True,
        )
    with c_nome:
        nome_digitado = st.text_input("Digite seu nome", value=estado.nome_jogador)
        if nome_digitado.strip():
            estado.nome_jogador = nome_digitado.strip()

    if st.button("Ok", use_container_width=True, type="primary"):
        estado.etapa = "modo_tema"
        st.rerun()

# ETAPA 4: Modo de Jogo, Bot, Tema e Botão "Jogar"
elif estado.etapa == "modo_tema":
    st.title("🎮 Modo e Tema do Jogo")
    estado.modo_jogo = st.radio(
        "Como deseja jogar?",
        ["Jogar com bot", "Jogar sozinho"],
        index=["Jogar com bot", "Jogar sozinho"].index(estado.modo_jogo),
        horizontal=True,
    )

    if estado.modo_jogo == "Jogar com bot":
        estado.bot_escolhido = st.selectbox(
            "Escolha o bot gato",
            list(BOTS_GATO.keys()),
            format_func=lambda k: f"{k} — {BOTS_GATO[k]['desc']}",
            index=list(BOTS_GATO.keys()).index(estado.bot_escolhido),
        )

    estado.tema = st.selectbox("Escolha o tema", list(TEMAS.keys()), index=list(TEMAS.keys()).index(estado.tema))

    t1, t2 = st.columns(2)
    with t1:
        estado.tema_tabuleiro = st.selectbox(
            "Tema do tabuleiro", list(PALETAS_TABULEIRO.keys()), index=list(PALETAS_TABULEIRO.keys()).index(estado.tema_tabuleiro)
        )
    with t2:
        estado.estilo_pecas = st.selectbox(
            "Estilo das peças", ESTILOS_PECAS, index=ESTILOS_PECAS.index(estado.estilo_pecas)
        )

    if st.button("Jogar", use_container_width=True, type="primary"):
        iniciar_partida(estado)
        st.rerun()

# ETAPA 5: Jogo de Xadrez 3D
elif estado.etapa == "jogo":
    st.title("♟️ Xadrez 3D")
    st.caption(
        f"Placar: **{estado.nome_jogador} {estado.pts_w}** x **{estado.pts_b} "
        f"{estado.bot_escolhido if estado.modo_jogo == 'Jogar com bot' else 'Lado Preto'}** | {estado.mensagem}"
    )

    img_jogo = renderizar_cena_3d(estado)
    renderizar_tabuleiro_3d_tocavel(img_jogo, estado.cam_r, estado.cam_c)

    # Controles direcionais (todas as direções) para câmera 3D e mobile/touch
    if not estado.fim_de_jogo:
        d1, d2, d3, d4, d5 = st.columns(5)
        with d1:
            if st.button("⬅️", use_container_width=True):
                mover_direcao_3d(estado, 0, -1)
                st.rerun()
        with d2:
            if st.button("⬆️", use_container_width=True):
                mover_direcao_3d(estado, -1, 0)
                st.rerun()
        with d3:
            if st.button("🎯 Toque", use_container_width=True):
                ao_tocar_casa(estado, estado.cursor_3d[0], estado.cursor_3d[1])
                st.rerun()
        with d4:
            if st.button("⬇️", use_container_width=True):
                mover_direcao_3d(estado, 1, 0)
                st.rerun()
        with d5:
            if st.button("➡️", use_container_width=True):
                mover_direcao_3d(estado, 0, 1)
                st.rerun()

        cols_let = "abcdefgh"
        pecas_vez = []
        for r in range(8):
            for c in range(8):
                p = estado.board[r][c]
                if p is not None and p[0] == estado.turno:
                    pecas_vez.append((f"{cols_let[c]}{8 - r} ({NOME_PECA[p[1]]})", (r, c)))

        if pecas_vez:
            m1, m2, m3 = st.columns([1.2, 1.2, 1])
            with m1:
                esc_o = st.selectbox("Peça", [x[0] for x in pecas_vez], key="sel_p_vez")
                r1, c1 = pecas_vez[[x[0] for x in pecas_vez].index(esc_o)][1]

            destinos = []
            for r2 in range(8):
                for c2 in range(8):
                    if movimento_valido(estado.board, r1, c1, r2, c2):
                        alvo = estado.board[r2][c2]
                        cap = f" [captura {NOME_PECA[alvo[1]]}]" if alvo else ""
                        destinos.append((f"{cols_let[c2]}{8 - r2}{cap}", (r2, c2)))

            with m2:
                if destinos:
                    esc_d = st.selectbox("Destino", [x[0] for x in destinos], key="sel_d_vez")
                    r2, c2 = destinos[[x[0] for x in destinos].index(esc_d)][1]
                else:
                    st.selectbox("Destino", ["Sem lances"], disabled=True, key="sel_d_vazio")
                    r2, c2 = None, None

            with m3:
                st.write("")
                st.write("")
                if st.button("♟️ Mover", use_container_width=True, type="primary", disabled=(r2 is None)):
                    aplicar_lance(estado, r1, c1, r2, c2)
                    if estado.modo_jogo == "Jogar com bot" and estado.turno == "b" and not estado.fim_de_jogo:
                        lance_bot(estado)
                    st.rerun()

    if estado.fim_de_jogo:
        st.error(
            f"**Fim de jogo!** Vencedor: **{estado.vencedor}** — "
            f"Placar final: {estado.nome_jogador} **{estado.pts_w}** x **{estado.pts_b}** "
            f"{estado.bot_escolhido if estado.modo_jogo == 'Jogar com bot' else 'Lado Preto'}"
        )
        if st.button("🔄 Reiniciar", use_container_width=True, type="primary"):
            reiniciar_tudo()
            st.rerun()
