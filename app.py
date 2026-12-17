import base64
import io
import math
import os
import random
from dataclasses import dataclass, field

from PIL import Image
import pygame
import streamlit as st
import streamlit.components.v1 as components

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

st.set_page_config(
    page_title="Xadrez 3D dos Gatos",
    page_icon="🐱",
    layout="centered",
)

W, H = 520, 560
OX, OY = W // 2, 130
TW, TH, TDEP = 48.0, 22.0, 9.0
STATE_KEY = "cat_chess_py_v1"

CAT_COLORS = {
    "Laranja": ((244, 140, 54), (178, 86, 22)),
    "Preto": ((38, 40, 51), (16, 18, 24)),
    "Branco": ((245, 247, 252), (188, 198, 218)),
    "Cinza": ((138, 147, 166), (88, 96, 114)),
    "Caramelo": ((201, 123, 66), (145, 82, 38)),
    "Galáctico": ((138, 92, 246), (82, 46, 175)),
}

CLOTHS = ["Sem roupa", "Manto Real", "Colete Espacial", "Cachecol"]
ACCS = ["Sem acessório", "Coroa", "Óculos", "Laço"]
LOOKS = ["Clássico", "Fofo", "Sombrio"]

BOTS = {
    "Sahur": {"cor": (244, 140, 54), "sombra": (178, 86, 22), "desc": "Gato Laranja Galáctico", "wins": 0},
    "Amora": {"cor": (38, 40, 51), "sombra": (16, 18, 24), "desc": "Gata Preta", "wins": 0},
    "Romeu": {"cor": (245, 247, 252), "sombra": (188, 198, 218), "desc": "Gato Branco", "wins": 0},
    "Luna Estelar": {"cor": (76, 201, 240), "sombra": (38, 132, 175), "desc": "Gata Desbloqueável", "wins": 1},
    "Imperador Miau": {"cor": (255, 183, 3), "sombra": (186, 122, 0), "desc": "Gato Desbloqueável", "wins": 2},
}

THEMES = {
    "Universo Galáctico": {"bg": (9, 13, 34), "w": (219, 227, 255), "b": (56, 65, 122), "hl": (78, 242, 255), "wins": 0},
    "Floresta Mágica": {"bg": (12, 33, 24), "w": (216, 243, 220), "b": (45, 106, 79), "hl": (149, 213, 178), "wins": 0},
    "Reino Medieval": {"bg": (29, 22, 16), "w": (230, 204, 178), "b": (127, 79, 36), "hl": (255, 209, 153), "wins": 0},
    "Luxo Dourado": {"bg": (23, 19, 10), "w": (255, 243, 196), "b": (156, 111, 25), "hl": (255, 224, 102), "wins": 1},
    "Futurista Neon": {"bg": (9, 8, 24), "w": (88, 82, 148), "b": (26, 24, 54), "hl": (78, 242, 255), "wins": 2},
    "Castelo de Gelo": {"bg": (12, 30, 46), "w": (224, 251, 252), "b": (61, 130, 171), "hl": (168, 218, 220), "wins": 2},
}

VAL = {"p": 1, "n": 3, "b": 3, "r": 5, "q": 9, "k": 100}
NAMES = {"p": "Peão", "r": "Torre", "n": "Cavalo", "b": "Bispo", "q": "Rainha", "k": "Rei"}


def init_board() -> list[list[tuple[str, str] | None]]:
    back = ["r", "n", "b", "q", "k", "b", "n", "r"]
    b: list[list[tuple[str, str] | None]] = [[None for _ in range(8)] for _ in range(8)]
    for c, t in enumerate(back):
        b[0][c] = ("b", t)
        b[1][c] = ("b", "p")
        b[6][c] = ("w", "p")
        b[7][c] = ("w", t)
    return b


@dataclass
class GameState:
    screen: str = "intro"  # intro | name | custom | menu | themes | config | credits | play
    player_name: str = "Jogador"
    cat_color: str = "Laranja"
    cat_cloth: str = "Sem roupa"
    cat_acc: str = "Sem acessório"
    cat_look: str = "Clássico"
    mode: str = "Contra IA"  # Contra IA | 2 Jogadores | Sozinho
    bot_name: str = "Sahur"
    diff: str = "Média"  # Fácil | Média | Difícil
    theme: str = "Universo Galáctico"
    wins: int = 0
    sound_on: bool = True
    music_on: bool = True
    top_view: bool = False
    paused: bool = False
    yaw: float = 0.0
    board: list[list[tuple[str, str] | None]] = field(default_factory=init_board)
    turn: str = "w"
    selected: tuple[int, int] | None = None
    castling: dict[str, bool] = field(default_factory=lambda: {"wK": True, "wQ": True, "bK": True, "bQ": True})
    en_passant: tuple[int, int] | None = None
    cap_w: list[str] = field(default_factory=list)
    cap_b: list[str] = field(default_factory=list)
    msg: str = "Sua vez! Mova uma peça."
    game_over: bool = False
    winner: str | None = None


def get_state() -> GameState:
    if STATE_KEY not in st.session_state:
        st.session_state[STATE_KEY] = GameState()
    return st.session_state[STATE_KEY]


def start_match(st_obj: GameState) -> None:
    st_obj.screen = "play"
    st_obj.board = init_board()
    st_obj.turn = "w"
    st_obj.selected = None
    st_obj.castling = {"wK": True, "wQ": True, "bK": True, "bQ": True}
    st_obj.en_passant = None
    st_obj.cap_w = []
    st_obj.cap_b = []
    st_obj.paused = False
    st_obj.game_over = False
    st_obj.winner = None
    st_obj.msg = f"{st_obj.player_name} começa!"


def in_bounds(r: int, c: int) -> bool:
    return 0 <= r < 8 and 0 <= c < 8


def clone_b(b: list[list[tuple[str, str] | None]]) -> list[list[tuple[str, str] | None]]:
    return [row[:] for row in b]


def find_king(b: list[list[tuple[str, str] | None]], color: str) -> tuple[int, int] | None:
    for r in range(8):
        for c in range(8):
            p = b[r][c]
            if p and p[0] == color and p[1] == "k":
                return (r, c)
    return None


def is_attacked(b: list[list[tuple[str, str] | None]], tr: int, tc: int, by: str) -> bool:
    p_dir = -1 if by == "w" else 1
    for dc in (-1, 1):
        pr, pc = tr - p_dir, tc - dc
        if in_bounds(pr, pc) and b[pr][pc] == (by, "p"):
            return True
    for dr, dc in ((-2,-1),(-2,1),(-1,-2),(-1,2),(1,-2),(1,2),(2,-1),(2,1)):
        nr, nc = tr + dr, tc + dc
        if in_bounds(nr, nc) and b[nr][nc] == (by, "n"):
            return True
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if (dr or dc) and in_bounds(tr + dr, tc + dc) and b[tr + dr][tc + dc] == (by, "k"):
                return True
    for dr, dc in ((-1,0),(1,0),(0,-1),(0,1)):
        nr, nc = tr + dr, tc + dc
        while in_bounds(nr, nc):
            p = b[nr][nc]
            if p:
                if p[0] == by and p[1] in ("r", "q"):
                    return True
                break
            nr += dr
            nc += dc
    for dr, dc in ((-1,-1),(-1,1),(1,-1),(1,1)):
        nr, nc = tr + dr, tc + dc
        while in_bounds(nr, nc):
            p = b[nr][nc]
            if p:
                if p[0] == by and p[1] in ("b", "q"):
                    return True
                break
            nr += dr
            nc += dc
    return False


def pseudo_moves(
    b: list[list[tuple[str, str] | None]],
    r: int,
    c: int,
    ep: tuple[int, int] | None,
    cast: dict[str, bool],
) -> list[dict]:
    p = b[r][c]
    if not p:
        return []
    color, ptype = p
    opp = "b" if color == "w" else "w"
    moves: list[dict] = []

    def add_step(nr: int, nc: int, extra: dict | None = None) -> None:
        if not in_bounds(nr, nc):
            return
        t = b[nr][nc]
        if not t or t[0] == opp:
            d = {"r": nr, "c": nc}
            if extra:
                d.update(extra)
            moves.append(d)

    if ptype == "p":
        d = -1 if color == "w" else 1
        sr = 6 if color == "w" else 1
        if in_bounds(r + d, c) and b[r + d][c] is None:
            moves.append({"r": r + d, "c": c})
            if r == sr and b[r + 2 * d][c] is None:
                moves.append({"r": r + 2 * d, "c": c, "double": True})
        for dc in (-1, 1):
            nr, nc = r + d, c + dc
            if not in_bounds(nr, nc):
                continue
            if b[nr][nc] and b[nr][nc][0] == opp:
                moves.append({"r": nr, "c": nc})
            elif ep == (nr, nc):
                moves.append({"r": nr, "c": nc, "ep": True})
    elif ptype == "n":
        for dr, dc in ((-2,-1),(-2,1),(-1,-2),(-1,2),(1,-2),(1,2),(2,-1),(2,1)):
            add_step(r + dr, c + dc)
    elif ptype == "k":
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr or dc:
                    add_step(r + dr, c + dc)
        if color == "w" and r == 7 and c == 4 and not is_attacked(b, 7, 4, "b"):
            if cast["wK"] and not b[7][5] and not b[7][6] and b[7][7] == ("w", "r") and not is_attacked(b, 7, 5, "b") and not is_attacked(b, 7, 6, "b"):
                moves.append({"r": 7, "c": 6, "castle": "K"})
            if cast["wQ"] and not b[7][3] and not b[7][2] and not b[7][1] and b[7][0] == ("w", "r") and not is_attacked(b, 7, 3, "b") and not is_attacked(b, 7, 2, "b"):
                moves.append({"r": 7, "c": 2, "castle": "Q"})
        if color == "b" and r == 0 and c == 4 and not is_attacked(b, 0, 4, "w"):
            if cast["bK"] and not b[0][5] and not b[0][6] and b[0][7] == ("b", "r") and not is_attacked(b, 0, 5, "w") and not is_attacked(b, 0, 6, "w"):
                moves.append({"r": 0, "c": 6, "castle": "K"})
            if cast["bQ"] and not b[0][3] and not b[0][2] and not b[0][1] and b[0][0] == ("b", "r") and not is_attacked(b, 0, 3, "w") and not is_attacked(b, 0, 2, "w"):
                moves.append({"r": 0, "c": 2, "castle": "Q"})
    else:
        dirs: list[tuple[int, int]] = []
        if ptype in ("r", "q"):
            dirs.extend([(-1,0),(1,0),(0,-1),(0,1)])
        if ptype in ("b", "q"):
            dirs.extend([(-1,-1),(-1,1),(1,-1),(1,1)])
        for dr, dc in dirs:
            nr, nc = r + dr, c + dc
            while in_bounds(nr, nc):
                if b[nr][nc] is None:
                    moves.append({"r": nr, "c": nc})
                else:
                    if b[nr][nc][0] == opp:
                        moves.append({"r": nr, "c": nc})
                    break
                nr += dr
                nc += dc
    return moves


def apply_raw(
    b: list[list[tuple[str, str] | None]],
    fr: int,
    fc: int,
    mv: dict,
    cast: dict[str, bool],
    ep: tuple[int, int] | None,
):
    nb = clone_b(b)
    ncast = cast.copy()
    nep = None
    p = nb[fr][fc]
    nb[fr][fc] = None
    if not p:
        return nb, ncast, nep
    color, ptype = p
    if mv.get("ep"):
        cap_r = fr
        nb[cap_r][mv["c"]] = None
    if mv.get("castle"):
        row = 7 if color == "w" else 0
        if mv["castle"] == "K":
            nb[row][5] = nb[row][7]
            nb[row][7] = None
        else:
            nb[row][3] = nb[row][0]
            nb[row][0] = None
    new_type = "q" if (ptype == "p" and mv["r"] in (0, 7)) else ptype
    nb[mv["r"]][mv["c"]] = (color, new_type)

    if ptype == "k":
        if color == "w":
            ncast["wK"] = False
            ncast["wQ"] = False
        else:
            ncast["bK"] = False
            ncast["bQ"] = False
    if ptype == "r":
        if (fr, fc) == (7, 7): ncast["wK"] = False
        if (fr, fc) == (7, 0): ncast["wQ"] = False
        if (fr, fc) == (0, 7): ncast["bK"] = False
        if (fr, fc) == (0, 0): ncast["bQ"] = False
    if mv.get("double"):
        nep = ((fr + mv["r"]) // 2, fc)
    return nb, ncast, nep


def legal_moves_at(st_obj: GameState, r: int, c: int) -> list[dict]:
    p = st_obj.board[r][c]
    if not p:
        return []
    opp = "b" if p[0] == "w" else "w"
    out: list[dict] = []
    for mv in pseudo_moves(st_obj.board, r, c, st_obj.en_passant, st_obj.castling):
        nb, _, _ = apply_raw(st_obj.board, r, c, mv, st_obj.castling, st_obj.en_passant)
        kp = find_king(nb, p[0])
        if kp and not is_attacked(nb, kp[0], kp[1], opp):
            out.append(mv)
    return out


def has_any_move(st_obj: GameState, color: str) -> bool:
    for r in range(8):
        for c in range(8):
            if st_obj.board[r][c] and st_obj.board[r][c][0] == color and legal_moves_at(st_obj, r, c):
                return True
    return False


def make_move(st_obj: GameState, fr: int, fc: int, mv: dict) -> None:
    p = st_obj.board[fr][fc]
    if not p or st_obj.game_over or st_obj.paused:
        return
    tr, tc = mv["r"], mv["c"]
    cap = st_obj.board[tr][tc]
    if mv.get("ep") and not cap:
        cap = st_obj.board[fr][tc]
    if cap:
        if cap[0] == "w":
            st_obj.cap_w.append(cap[1])
        else:
            st_obj.cap_b.append(cap[1])

    nb, ncast, nep = apply_raw(st_obj.board, fr, fc, mv, st_obj.castling, st_obj.en_passant)
    st_obj.board = nb
    st_obj.castling = ncast
    st_obj.en_passant = nep
    st_obj.selected = None

    cols = "abcdefgh"
    st_obj.msg = f"{NAMES[p[1]]} {cols[fc]}{8-fr} → {cols[tc]}{8-tr}" + (" (Captura!)" if cap else "")

    nxt = "b" if st_obj.turn == "w" else "w"
    opp = "w" if nxt == "b" else "b"
    kp = find_king(st_obj.board, nxt)
    in_chk = bool(kp and is_attacked(st_obj.board, kp[0], kp[1], opp))
    any_m = has_any_move(st_obj, nxt)

    if not any_m:
        st_obj.game_over = True
        if in_chk:
            win_side = "Brancas" if opp == "w" else "Pretas"
            st_obj.winner = st_obj.player_name if opp == "w" else (st_obj.bot_name if st_obj.mode == "Contra IA" else "Pretas")
            if opp == "w":
                st_obj.wins += 1
            st_obj.msg = f"Xeque-mate! Vitória das {win_side}!"
        else:
            st_obj.winner = "Empate"
            st_obj.msg = "Empate por afogamento!"
        return

    st_obj.turn = nxt
    if in_chk:
        st_obj.msg += " — XEQUE!"


def ai_turn(st_obj: GameState) -> None:
    if st_obj.game_over or st_obj.paused or st_obj.mode != "Contra IA" or st_obj.turn != "b":
        return
    opts = []
    for r in range(8):
        for c in range(8):
            if st_obj.board[r][c] and st_obj.board[r][c][0] == "b":
                for mv in legal_moves_at(st_obj, r, c):
                    opts.append((r, c, mv))
    if not opts:
        return

    if st_obj.diff == "Fácil":
        fr, fc, mv = random.choice(opts)
    else:
        best_s = -1e9
        best_list = []
        for fr, fc, mv in opts:
            nb, _, _ = apply_raw(st_obj.board, fr, fc, mv, st_obj.castling, st_obj.en_passant)
            score = 0.0
            for r in range(8):
                for c in range(8):
                    cell = nb[r][c]
                    if cell:
                        v = VAL[cell[1]]
                        score += v if cell[0] == "b" else -v
            if st_obj.diff == "Média":
                score += random.uniform(-1.5, 1.5)
            else:
                if is_attacked(nb, mv["r"], mv["c"], "w"):
                    moved_p = nb[mv["r"]][mv["c"]]
                    if moved_p:
                        score -= VAL[moved_p[1]] * 0.6
            if score > best_s:
                best_s = score
                best_list = [(fr, fc, mv)]
            elif abs(score - best_s) < 1e-6:
                best_list.append((fr, fc, mv))
        fr, fc, mv = random.choice(best_list)
    make_move(st_obj, fr, fc, mv)


def proj(r: float, c: float, z: float = 0.0, yaw: float = 0.0, top: bool = False) -> tuple[int, int]:
    dc = c - 3.5
    dr = r - 3.5
    ang = math.radians(yaw)
    rc = dc * math.cos(ang) - dr * math.sin(ang)
    rr = dc * math.sin(ang) + dr * math.cos(ang)
    if top:
        x = OX + rc * 44.0
        y = (OY + 125) + rr * 44.0 - z * 0.6
    else:
        x = OX + (rc - rr) * (TW * 0.5)
        y = OY + (rc + rr) * (TH * 0.5) - z
    return int(round(x)), int(round(y))


def draw_cat(surf: pygame.Surface, x: int, y: int, cor: tuple[int, int, int], sombra: tuple[int, int, int], cloth: str, acc: str) -> None:
    pygame.draw.ellipse(surf, (8, 10, 16), (x - 16, y + 8, 32, 9))
    pygame.draw.ellipse(surf, sombra, (x - 14, y - 8, 28, 18))
    pygame.draw.ellipse(surf, cor, (x - 15, y - 9, 28, 17))
    if cloth == "Manto Real":
        pygame.draw.rect(surf, (195, 52, 72), (x - 12, y - 6, 24, 11), border_radius=4)
    elif cloth == "Colete Espacial":
        pygame.draw.rect(surf, (76, 201, 240), (x - 12, y - 6, 24, 11), border_radius=4)
    elif cloth == "Cachecol":
        pygame.draw.rect(surf, (255, 183, 3), (x - 12, y - 8, 24, 5), border_radius=2)

    pygame.draw.circle(surf, sombra, (x + 1, y - 13), 11)
    pygame.draw.circle(surf, cor, (x, y - 14), 11)
    pygame.draw.polygon(surf, cor, [(x - 9, y - 20), (x - 11, y - 30), (x - 2, y - 23)])
    pygame.draw.polygon(surf, cor, [(x + 9, y - 20), (x + 11, y - 30), (x + 2, y - 23)])
    pygame.draw.circle(surf, (20, 22, 30), (x - 4, y - 15), 2)
    pygame.draw.circle(surf, (20, 22, 30), (x + 4, y - 15), 2)

    if acc == "Coroa":
        pygame.draw.polygon(surf, (255, 210, 65), [(x - 8, y - 24), (x - 8, y - 31), (x - 3, y - 27), (x, y - 32), (x + 3, y - 27), (x + 8, y - 31), (x + 8, y - 24)])
    elif acc == "Óculos":
        pygame.draw.rect(surf, (78, 242, 255), (x - 9, y - 17, 7, 5), border_radius=1)
        pygame.draw.rect(surf, (78, 242, 255), (x + 2, y - 17, 7, 5), border_radius=1)
    elif acc == "Laço":
        pygame.draw.polygon(surf, (255, 77, 109), [(x, y - 7), (x - 6, y - 10), (x - 6, y - 4)])
        pygame.draw.polygon(surf, (255, 77, 109), [(x, y - 7), (x + 6, y - 10), (x + 6, y - 4)])


def draw_piece(surf: pygame.Surface, r: int, c: int, color: str, ptype: str, yaw: float, top: bool, sel: bool) -> None:
    z = 7.0 if sel else 2.0
    cx, cy = proj(r + 0.5, c + 0.5, z, yaw, top)
    _, sy = proj(r + 0.5, c + 0.5, 0.0, yaw, top)
    fill = (250, 252, 255) if color == "w" else (38, 40, 54)
    side = (195, 202, 218) if color == "w" else (16, 18, 26)
    edge = (20, 22, 30) if color == "w" else (240, 244, 252)

    pygame.draw.ellipse(surf, (8, 10, 16), (cx - 11, sy - 3, 22, 8))
    pygame.draw.ellipse(surf, side, (cx - 11, cy + 4, 22, 8))
    pygame.draw.ellipse(surf, fill, (cx - 11, cy + 2, 22, 8))
    pygame.draw.ellipse(surf, edge, (cx - 11, cy + 2, 22, 8), 2)

    if ptype == "p":
        pygame.draw.polygon(surf, fill, [(cx - 6, cy + 5), (cx - 3, cy - 4), (cx + 3, cy - 4), (cx + 6, cy + 5)])
        pygame.draw.circle(surf, fill, (cx, cy - 8), 4)
        pygame.draw.circle(surf, edge, (cx, cy - 8), 4, 2)
    elif ptype == "r":
        pygame.draw.rect(surf, fill, (cx - 7, cy - 10, 14, 15), border_radius=2)
        pygame.draw.rect(surf, edge, (cx - 7, cy - 10, 14, 15), 2, border_radius=2)
    elif ptype == "n":
        pts = [(cx - 6, cy + 5), (cx - 5, cy - 6), (cx, cy - 14), (cx + 7, cy - 10), (cx + 8, cy - 5), (cx + 3, cy - 2), (cx + 5, cy + 5)]
        pygame.draw.polygon(surf, fill, pts)
        pygame.draw.polygon(surf, edge, pts, 2)
    elif ptype == "b":
        pts = [(cx - 6, cy + 5), (cx - 4, cy - 10), (cx, cy - 16), (cx + 4, cy - 10), (cx + 6, cy + 5)]
        pygame.draw.polygon(surf, fill, pts)
        pygame.draw.polygon(surf, edge, pts, 2)
    elif ptype == "q":
        pts = [(cx - 7, cy + 5), (cx - 9, cy - 11), (cx - 3, cy - 5), (cx, cy - 17), (cx + 3, cy - 5), (cx + 9, cy - 11), (cx + 7, cy + 5)]
        pygame.draw.polygon(surf, fill, pts)
        pygame.draw.polygon(surf, edge, pts, 2)
    elif ptype == "k":
        pts = [(cx - 7, cy + 5), (cx - 5, cy - 11), (cx + 5, cy - 11), (cx + 7, cy + 5)]
        pygame.draw.polygon(surf, fill, pts)
        pygame.draw.polygon(surf, edge, pts, 2)
        pygame.draw.line(surf, (255, 210, 65), (cx, cy - 20), (cx, cy - 11), 2)
        pygame.draw.line(surf, (255, 210, 65), (cx - 3, cy - 16), (cx + 3, cy - 16), 2)


def render_3d_board(st_obj: GameState) -> Image.Image:
    pygame.init()
    theme = THEMES.get(st_obj.theme, THEMES["Universo Galáctico"])
    surf = pygame.Surface((W, H))
    surf.fill(theme["bg"])

    # Gato adversário no topo (se Contra IA)
    if st_obj.mode == "Contra IA":
        binfo = BOTS.get(st_obj.bot_name, BOTS["Sahur"])
        draw_cat(surf, 36, 48, binfo["cor"], binfo["sombra"], "Sem roupa", "Sem acessório")

    valid_dests = {(m["r"], m["c"]) for m in legal_moves_at(st_obj, *st_obj.selected)} if st_obj.selected else set()

    for r in range(8):
        for c in range(8):
            base_c = theme["w"] if (r + c) % 2 == 0 else theme["b"]
            shade_c = tuple(max(0, ch - 55) for ch in base_c)
            p0 = proj(r, c, 0.0, st_obj.yaw, st_obj.top_view)
            p1 = proj(r, c + 1, 0.0, st_obj.yaw, st_obj.top_view)
            p2 = proj(r + 1, c + 1, 0.0, st_obj.yaw, st_obj.top_view)
            p3 = proj(r + 1, c, 0.0, st_obj.yaw, st_obj.top_view)

            if not st_obj.top_view:
                if r == 7:
                    pygame.draw.polygon(surf, shade_c, [p3, p2, (p2[0], p2[1] + int(TDEP)), (p3[0], p3[1] + int(TDEP))])
                if c == 7:
                    pygame.draw.polygon(surf, shade_c, [p1, (p1[0], p1[1] + int(TDEP)), (p2[0], p2[1] + int(TDEP)), p2])

            pygame.draw.polygon(surf, base_c, [p0, p1, p2, p3])
            pygame.draw.polygon(surf, (20, 24, 38), [p0, p1, p2, p3], 1)

            if st_obj.selected == (r, c):
                pygame.draw.polygon(surf, (255, 230, 109), [p0, p1, p2, p3], 3)
            elif (r, c) in valid_dests:
                mx, my = proj(r + 0.5, c + 0.5, 1.0, st_obj.yaw, st_obj.top_view)
                pygame.draw.circle(surf, theme["hl"], (mx, my), 5)

    for soma in range(15):
        for r in range(8):
            c = soma - r
            if 0 <= c < 8 and st_obj.board[r][c]:
                color, ptype = st_obj.board[r][c]
                draw_piece(surf, r, c, color, ptype, st_obj.yaw, st_obj.top_view, st_obj.selected == (r, c))

    # Gato personalizado do jogador embaixo
    c_cor, c_som = CAT_COLORS.get(st_obj.cat_color, CAT_COLORS["Laranja"])
    draw_cat(surf, 36, H - 22, c_cor, c_som, st_obj.cat_cloth, st_obj.cat_acc)

    return Image.frombytes("RGB", (W, H), pygame.image.tostring(surf, "RGB"))


def render_touch_canvas(img: Image.Image) -> None:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    components.html(
        f"""
        <div style="display:flex;justify-content:center;width:100%;">
          <img id="boardPy3D" src="data:image/png;base64,{b64}"
               style="width:100%;max-width:{W}px;aspect-ratio:{W}/{H};border-radius:12px;cursor:pointer;touch-action:manipulation;" />
        </div>
        <script>
        (function() {{
            const img = document.getElementById('boardPy3D');
            if (!img) return;
            img.addEventListener('click', (e) => {{
                const rect = img.getBoundingClientRect();
                const sx = (e.clientX - rect.left) * ({W} / rect.width);
                const sy = (e.clientY - rect.top) * ({H} / rect.height);
                const dx = sx - {OX};
                const dy = sy - {OY};
                const u = dx / ({TW} * 0.5);
                const v = dy / ({TH} * 0.5);
                const c = Math.floor((u + v) * 0.5) + 4;
                const r = Math.floor((v - u) * 0.5) + 4;
                if (r >= 0 && r < 8 && c >= 0 && c < 8) {{
                    const url = new URL(window.parent.location.href);
                    url.searchParams.set('sq', r + '_' + c + '_' + Date.now());
                    window.parent.history.replaceState({{}}, '', url.toString());
                }}
            }});
        }})();
        </script>
        """,
        height=575,
    )


def audio_bridge(music_on: bool) -> None:
    components.html(
        f"""
        <script>
        (function() {{
            const pw = window.parent;
            const on = {str(music_on).lower()};
            if (!pw.__catChessAudio) {{
                const AC = pw.AudioContext || pw.webkitAudioContext;
                if (AC) {{
                    const ctx = new AC();
                    const mel = [523, 659, 784, 659, 880, 784, 659, 587];
                    let i = 0;
                    const id = setInterval(() => {{
                        if (!pw.__catChessAudio || !pw.__catChessAudio.on) return;
                        if (ctx.state === 'suspended') ctx.resume().catch(() => {{}});
                        const osc = ctx.createOscillator();
                        const g = ctx.createGain();
                        osc.type = 'triangle';
                        osc.frequency.setValueAtTime(mel[i++ % mel.length], ctx.currentTime);
                        g.gain.setValueAtTime(0.03, ctx.currentTime);
                        g.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.14);
                        osc.connect(g); g.connect(ctx.destination);
                        osc.start(); osc.stop(ctx.currentTime + 0.15);
                    }}, 240);
                    pw.__catChessAudio = {{ ctx, id, on }};
                }}
            }} else {{
                pw.__catChessAudio.on = on;
            }}
        }})();
        </script>
        """,
        height=0,
    )


def on_square_tap(st_obj: GameState, r: int, c: int) -> None:
    if st_obj.game_over or st_obj.paused or not in_bounds(r, c):
        return
    if st_obj.mode == "Contra IA" and st_obj.turn == "b":
        return

    if st_obj.selected:
        mvs = legal_moves_at(st_obj, *st_obj.selected)
        chosen = next((m for m in mvs if m["r"] == r and m["c"] == c), None)
        if chosen:
            make_move(st_obj, st_obj.selected[0], st_obj.selected[1], chosen)
            if st_obj.mode == "Contra IA" and st_obj.turn == "b" and not st_obj.game_over:
                ai_turn(st_obj)
            return

    cell = st_obj.board[r][c]
    if cell and cell[0] == st_obj.turn:
        st_obj.selected = (r, c)
        cols = "abcdefgh"
        st_obj.msg = f"Selecionado {NAMES[cell[1]]} em {cols[c]}{8-r}."
    else:
        st_obj.selected = None


st_obj = get_state()
raw_sq = st.query_params.get("sq")
if raw_sq and st_obj.screen == "play":
    parts = str(raw_sq).split("_")
    if len(parts) >= 2 and parts[0].isdigit() and parts[1].isdigit():
        on_square_tap(st_obj, int(parts[0]), int(parts[1]))
        st.query_params.clear()

audio_bridge(st_obj.music_on)

# Botão superior Música ON/OFF
_, c_mus = st.columns([3, 1])
with c_mus:
    if st.button("🎵 ON" if st_obj.music_on else "🔇 OFF", use_container_width=True):
        st_obj.music_on = not st_obj.music_on
        st.rerun()

# 1. TELA INICIAL — GATO GALÁCTICO
if st_obj.screen == "intro":
    st.title("🌌 Xadrez 3D dos Gatos")
    st.info('💬 **"Olá, humano! Que tal personalizar seu xadrez?"**')
    if st.button("Prosseguir ➜", use_container_width=True, type="primary"):
        st_obj.screen = "name"
        st.rerun()

# 2. NOME DO JOGADOR
elif st_obj.screen == "name":
    st.title("✍️ Seu Nome")
    val = st.text_input("Digite seu nome:", value=st_obj.player_name)
    if st.button("Confirmar", use_container_width=True, type="primary"):
        st_obj.player_name = val.strip() or "Jogador"
        st_obj.screen = "custom"
        st.rerun()

# 3. PERSONALIZAÇÃO DO GATO
elif st_obj.screen == "custom":
    st.title("🐱 Personalize seu Gato")
    st_obj.cat_color = st.selectbox("Cor do gato", list(CAT_COLORS.keys()), index=list(CAT_COLORS.keys()).index(st_obj.cat_color))
    st_obj.cat_cloth = st.selectbox("Roupa", CLOTHS, index=CLOTHS.index(st_obj.cat_cloth))
    st_obj.cat_acc = st.selectbox("Acessório", ACCS, index=ACCS.index(st_obj.cat_acc))
    st_obj.cat_look = st.selectbox("Aparência", LOOKS, index=LOOKS.index(st_obj.cat_look))
    if st.button("Salvar e Ir ao Menu", use_container_width=True, type="primary"):
        st_obj.screen = "menu"
        st.rerun()

# 4. MENU PRINCIPAL
elif st_obj.screen == "menu":
    st.title("♟️ Menu Principal")
    st.caption(f"Jogador: **{st_obj.player_name}** | Gato: **{st_obj.cat_color}** | Vitórias: **{st_obj.wins}**")

    st_obj.mode = st.radio("Modo de jogo", ["Contra IA", "2 Jogadores", "Sozinho"], index=["Contra IA", "2 Jogadores", "Sozinho"].index(st_obj.mode), horizontal=True)
    if st_obj.mode == "Contra IA":
        unlocked_bots = [k for k, v in BOTS.items() if st_obj.wins >= v["wins"]]
        if st_obj.bot_name not in unlocked_bots:
            st_obj.bot_name = unlocked_bots[0]
        st_obj.bot_name = st.selectbox("Adversário", unlocked_bots, format_func=lambda k: f"{k} ({BOTS[k]['desc']})", index=unlocked_bots.index(st_obj.bot_name))
        st_obj.diff = st.select_slider("Dificuldade da IA", ["Fácil", "Média", "Difícil"], value=st_obj.diff)

    if st.button("▶ Jogar", use_container_width=True, type="primary"):
        start_match(st_obj)
        st.rerun()

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        if st.button("🐱 Gato", use_container_width=True):
            st_obj.screen = "custom"
            st.rerun()
    with m2:
        if st.button("🎨 Temas", use_container_width=True):
            st_obj.screen = "themes"
            st.rerun()
    with m3:
        if st.button("⚙ Config", use_container_width=True):
            st_obj.screen = "config"
            st.rerun()
    with m4:
        if st.button("✨ Créditos", use_container_width=True):
            st_obj.screen = "credits"
            st.rerun()

# 5. TEMAS
elif st_obj.screen == "themes":
    st.title("🎨 Temas")
    unlocked_t = [k for k, v in THEMES.items() if st_obj.wins >= v["wins"]]
    if st_obj.theme not in unlocked_t:
        st_obj.theme = unlocked_t[0]
    st_obj.theme = st.selectbox("Escolha o tema", unlocked_t, index=unlocked_t.index(st_obj.theme))
    if st.button("Voltar ao Menu", use_container_width=True):
        st_obj.screen = "menu"
        st.rerun()

# 6. CONFIGURAÇÕES
elif st_obj.screen == "config":
    st.title("⚙ Configurações")
    st_obj.sound_on = st.toggle("Sons ao mover/capturar", value=st_obj.sound_on)
    st_obj.music_on = st.toggle("Música ambiente", value=st_obj.music_on)
    st_obj.top_view = st.toggle("Visão superior (câmera de cima)", value=st_obj.top_view)
    if st.button("Voltar ao Menu", use_container_width=True):
        st_obj.screen = "menu"
        st.rerun()

# 7. CRÉDITOS
elif st_obj.screen == "credits":
    st.title("✨ Créditos")
    st.write("Xadrez 3D dos Gatos em Python (`streamlit` + `pygame-ce`) — Sahur, Amora, Romeu e gatos desbloqueáveis.")
    if st.button("Voltar ao Menu", use_container_width=True):
        st_obj.screen = "menu"
        st.rerun()

# 8. JOGO EM ANDAMENTO
elif st_obj.screen == "play":
    opp = st_obj.bot_name if st_obj.mode == "Contra IA" else ("Amigo" if st_obj.mode == "2 Jogadores" else "Espelho")
    st.caption(f"**{st_obj.player_name}** vs **{opp}** | Vez: **{'Brancas' if st_obj.turn == 'w' else 'Pretas'}** | {st_obj.msg}")
    st.caption(f"Capturadas B: {', '.join(st_obj.cap_b) or '—'} | Capturadas P: {', '.join(st_obj.cap_w) or '—'}")

    img = render_3d_board(st_obj)
    render_touch_canvas(img)

    # Controles de câmera e partida
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        if st.button("⟲", use_container_width=True):
            st_obj.yaw = (st_obj.yaw - 22) % 360
            st.rerun()
    with c2:
        if st.button("⟳", use_container_width=True):
            st_obj.yaw = (st_obj.yaw + 22) % 360
            st.rerun()
    with c3:
        if st.button("⊤", use_container_width=True):
            st_obj.top_view = not st_obj.top_view
            st.rerun()
    with c4:
        if st.button("⏸" if not st_obj.paused else "▶", use_container_width=True):
            st_obj.paused = not st_obj.paused
            st.rerun()
    with c5:
        if st.button("✕", use_container_width=True):
            st_obj.screen = "menu"
            st.rerun()

    # Seletor de lance (mobile/touch e teclado)
    if not st_obj.game_over and not st_obj.paused:
        cols_l = "abcdefgh"
        origins = []
        for r in range(8):
            for c in range(8):
                cell = st_obj.board[r][c]
                if cell and cell[0] == st_obj.turn and legal_moves_at(st_obj, r, c):
                    origins.append((f"{cols_l[c]}{8-r} ({NAMES[cell[1]]})", (r, c)))

        if origins:
            s1, s2, s3 = st.columns([1.2, 1.2, 1])
            with s1:
                o_lbl = st.selectbox("Peça", [x[0] for x in origins], key="py_o")
                fr, fc = origins[[x[0] for x in origins].index(o_lbl)][1]
            mvs = legal_moves_at(st_obj, fr, fc)
            d_lbls = [f"{cols_l[m['c']]}{8-m['r']}" for m in mvs]
            with s2:
                d_choice = st.selectbox("Destino", d_lbls, key="py_d")
                mv = mvs[d_lbls.index(d_choice)]
            with s3:
                st.write("")
                st.write("")
                if st.button("Mover", use_container_width=True, type="primary"):
                    make_move(st_obj, fr, fc, mv)
                    if st_obj.mode == "Contra IA" and st_obj.turn == "b" and not st_obj.game_over:
                        ai_turn(st_obj)
                    st.rerun()

    if st_obj.game_over:
        st.error(f"**Fim de Jogo!** {st_obj.msg}")
        if st.button("🔄 Reiniciar", use_container_width=True, type="primary"):
            start_match(st_obj)
            st.rerun()
