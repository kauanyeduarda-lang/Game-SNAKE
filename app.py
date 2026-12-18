import random
import streamlit as st

st.set_page_config(
    page_title="Chess Arena",
    page_icon="♟️",
    layout="wide",
)

GLYPHS = {
    "w": {"k": "♔", "q": "♕", "r": "♖", "b": "♗", "n": "♘", "p": "♙"},
    "b": {"k": "♚", "q": "♛", "r": "♜", "b": "♝", "n": "♞", "p": "♟"},
}
VAL = {"p": 1, "n": 3, "b": 3, "r": 5, "q": 9, "k": 0}
FILES = "abcdefgh"


def initial_board():
    back = ["r", "n", "b", "q", "k", "b", "n", "r"]
    board = [[None for _ in range(8)] for _ in range(8)]
    for c, piece in enumerate(back):
        board[0][c] = {"c": "b", "t": piece}
        board[1][c] = {"c": "b", "t": "p"}
        board[6][c] = {"c": "w", "t": "p"}
        board[7][c] = {"c": "w", "t": piece}
    return board


def clone_board(board):
    return [[cell.copy() if cell else None for cell in row] for row in board]


def in_bounds(r, c):
    return 0 <= r < 8 and 0 <= c < 8


def find_king(board, color):
    for r in range(8):
        for c in range(8):
            cell = board[r][c]
            if cell and cell["c"] == color and cell["t"] == "k":
                return (r, c)
    return None


def is_attacked(board, tr, tc, by_color):
    p_dir = -1 if by_color == "w" else 1
    for dc in (-1, 1):
        pr, pc = tr - p_dir, tc - dc
        if in_bounds(pr, pc):
            cell = board[pr][pc]
            if cell and cell["c"] == by_color and cell["t"] == "p":
                return True

    knight_offsets = [(-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1)]
    for dr, dc in knight_offsets:
        nr, nc = tr + dr, tc + dc
        if in_bounds(nr, nc):
            cell = board[nr][nc]
            if cell and cell["c"] == by_color and cell["t"] == "n":
                return True

    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr or dc:
                nr, nc = tr + dr, tc + dc
                if in_bounds(nr, nc):
                    cell = board[nr][nc]
                    if cell and cell["c"] == by_color and cell["t"] == "k":
                        return True

    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        nr, nc = tr + dr, tc + dc
        while in_bounds(nr, nc):
            cell = board[nr][nc]
            if cell:
                if cell["c"] == by_color and cell["t"] in ("r", "q"):
                    return True
                break
            nr += dr
            nc += dc

    for dr, dc in [(-1, -1), (-1, 1), (1, -1), (1, 1)]:
        nr, nc = tr + dr, tc + dc
        while in_bounds(nr, nc):
            cell = board[nr][nc]
            if cell:
                if cell["c"] == by_color and cell["t"] in ("b", "q"):
                    return True
                break
            nr += dr
            nc += dc

    return False


def pseudo_moves(board, r, c, ep_sq, castling):
    piece = board[r][c]
    if not piece:
        return []
    color, ptype = piece["c"], piece["t"]
    opp = "b" if color == "w" else "w"
    moves = []

    def push(nr, nc, extra=None):
        if not in_bounds(nr, nc):
            return
        target = board[nr][nc]
        if not target or target["c"] == opp:
            mv = {"r": nr, "c": nc}
            if extra:
                mv.update(extra)
            moves.append(mv)

    if ptype == "p":
        direction = -1 if color == "w" else 1
        start_row = 6 if color == "w" else 1
        if in_bounds(r + direction, c) and board[r + direction][c] is None:
            moves.append({"r": r + direction, "c": c})
            if r == start_row and board[r + 2 * direction][c] is None:
                moves.append({"r": r + 2 * direction, "c": c, "dbl": True})
        for dc in (-1, 1):
            nr, nc = r + direction, c + dc
            if not in_bounds(nr, nc):
                continue
            target = board[nr][nc]
            if target and target["c"] == opp:
                moves.append({"r": nr, "c": nc})
            elif ep_sq == (nr, nc):
                moves.append({"r": nr, "c": nc, "ep": True})
    elif ptype == "n":
        for dr, dc in [(-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1)]:
            push(r + dr, c + dc)
    elif ptype == "k":
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr or dc:
                    push(r + dr, c + dc)
        if color == "w" and r == 7 and c == 4 and not is_attacked(board, 7, 4, "b"):
            if (
                castling["wK"]
                and board[7][5] is None
                and board[7][6] is None
                and board[7][7] == {"c": "w", "t": "r"}
                and not is_attacked(board, 7, 5, "b")
                and not is_attacked(board, 7, 6, "b")
            ):
                moves.append({"r": 7, "c": 6, "castle": "K"})
            if (
                castling["wQ"]
                and board[7][3] is None
                and board[7][2] is None
                and board[7][1] is None
                and board[7][0] == {"c": "w", "t": "r"}
                and not is_attacked(board, 7, 3, "b")
                and not is_attacked(board, 7, 2, "b")
            ):
                moves.append({"r": 7, "c": 2, "castle": "Q"})
        if color == "b" and r == 0 and c == 4 and not is_attacked(board, 0, 4, "w"):
            if (
                castling["bK"]
                and board[0][5] is None
                and board[0][6] is None
                and board[0][7] == {"c": "b", "t": "r"}
                and not is_attacked(board, 0, 5, "w")
                and not is_attacked(board, 0, 6, "w")
            ):
                moves.append({"r": 0, "c": 6, "castle": "K"})
            if (
                castling["bQ"]
                and board[0][3] is None
                and board[0][2] is None
                and board[0][1] is None
                and board[0][0] == {"c": "b", "t": "r"}
                and not is_attacked(board, 0, 3, "w")
                and not is_attacked(board, 0, 2, "w")
            ):
                moves.append({"r": 0, "c": 2, "castle": "Q"})
    else:
        dirs = []
        if ptype in ("r", "q"):
            dirs.extend([(-1, 0), (1, 0), (0, -1), (0, 1)])
        if ptype in ("b", "q"):
            dirs.extend([(-1, -1), (-1, 1), (1, -1), (1, 1)])
        for dr, dc in dirs:
            nr, nc = r + dr, c + dc
            while in_bounds(nr, nc):
                target = board[nr][nc]
                if target is None:
                    moves.append({"r": nr, "c": nc})
                else:
                    if target["c"] == opp:
                        moves.append({"r": nr, "c": nc})
                    break
                nr += dr
                nc += dc

    return moves


def apply_raw(board, fr, fc, mv, castling, ep_sq, promo=None):
    nb = clone_board(board)
    nc = castling.copy()
    nep = None
    piece = nb[fr][fc]
    nb[fr][fc] = None

    if mv.get("ep"):
        nb[fr][mv["c"]] = None
    if mv.get("castle"):
        row = 7 if piece["c"] == "w" else 0
        if mv["castle"] == "K":
            nb[row][5] = nb[row][7]
            nb[row][7] = None
        else:
            nb[row][3] = nb[row][0]
            nb[row][0] = None

    nb[mv["r"]][mv["c"]] = {"c": piece["c"], "t": promo or piece["t"]}

    if piece["t"] == "k":
        if piece["c"] == "w":
            nc["wK"] = False
            nc["wQ"] = False
        else:
            nc["bK"] = False
            nc["bQ"] = False
    if piece["t"] == "r":
        if (fr, fc) == (7, 7):
            nc["wK"] = False
        if (fr, fc) == (7, 0):
            nc["wQ"] = False
        if (fr, fc) == (0, 7):
            nc["bK"] = False
        if (fr, fc) == (0, 0):
            nc["bQ"] = False
    if mv.get("dbl"):
        nep = ((fr + mv["r"]) // 2, fc)

    return nb, nc, nep


def legal_moves_at(board, r, c, castling, ep_sq):
    piece = board[r][c]
    if not piece:
        return []
    opp = "b" if piece["c"] == "w" else "w"
    legal = []
    for mv in pseudo_moves(board, r, c, ep_sq, castling):
        promo = "q" if (piece["t"] == "p" and mv["r"] in (0, 7)) else None
        nb, _, _ = apply_raw(board, r, c, mv, castling, ep_sq, promo=promo)
        king = find_king(nb, piece["c"])
        if king and not is_attacked(nb, king[0], king[1], opp):
            legal.append(mv)
    return legal


def has_any_move(board, color, castling, ep_sq):
    for r in range(8):
        for c in range(8):
            cell = board[r][c]
            if cell and cell["c"] == color and legal_moves_at(board, r, c, castling, ep_sq):
                return True
    return False


def eval_board(board):
    score = 0.0
    for r in range(8):
        for c in range(8):
            cell = board[r][c]
            if not cell:
                continue
            center = (3.5 - abs(c - 3.5)) * 0.06 + (3.5 - abs(r - 3.5)) * 0.04
            val = VAL[cell["t"]] + center
            score += val if cell["c"] == "b" else -val
    return score


def init_state():
    if "chess_state" not in st.session_state:
        st.session_state.chess_state = {
            "board": initial_board(),
            "turn": "w",
            "castling": {"wK": True, "wQ": True, "bK": True, "bQ": True},
            "ep": None,
            "selected": None,
            "last_move": None,
            "cap_w": [],
            "cap_b": [],
            "history": [],
            "san": [],
            "flipped": False,
            "game_over": False,
            "status": "Vez das Brancas",
            "pending_promo": None,
        }


def snapshot(s):
    return {
        "board": clone_board(s["board"]),
        "turn": s["turn"],
        "castling": s["castling"].copy(),
        "ep": s["ep"],
        "last_move": s["last_move"],
        "cap_w": s["cap_w"].copy(),
        "cap_b": s["cap_b"].copy(),
        "san": s["san"].copy(),
        "game_over": s["game_over"],
        "status": s["status"],
    }


def restore_snapshot(s, snap):
    s["board"] = snap["board"]
    s["turn"] = snap["turn"]
    s["castling"] = snap["castling"]
    s["ep"] = snap["ep"]
    s["last_move"] = snap["last_move"]
    s["cap_w"] = snap["cap_w"]
    s["cap_b"] = snap["cap_b"]
    s["san"] = snap["san"]
    s["game_over"] = snap["game_over"]
    s["status"] = snap["status"]
    s["selected"] = None
    s["pending_promo"] = None


def execute_move(s, fr, fc, mv, promo=None):
    piece = s["board"][fr][fc]
    if not piece or s["game_over"]:
        return

    if piece["t"] == "p" and mv["r"] in (0, 7) and promo is None:
        s["pending_promo"] = {"fr": fr, "fc": fc, "mv": mv}
        return

    s["history"].append(snapshot(s))

    captured = s["board"][fr][mv["c"]] if mv.get("ep") else s["board"][mv["r"]][mv["c"]]
    if captured:
        if captured["c"] == "w":
            s["cap_w"].append(captured["t"])
        else:
            s["cap_b"].append(captured["t"])

    nb, nc, nep = apply_raw(s["board"], fr, fc, mv, s["castling"], s["ep"], promo=promo)
    s["board"] = nb
    s["castling"] = nc
    s["ep"] = nep
    s["last_move"] = (fr, fc, mv["r"], mv["c"])
    s["selected"] = None
    s["pending_promo"] = None

    if mv.get("castle") == "K":
        san_move = "O-O"
    elif mv.get("castle") == "Q":
        san_move = "O-O-O"
    else:
        pt = "" if piece["t"] == "p" else piece["t"].upper()
        cap_part = ((FILES[fc] if piece["t"] == "p" else "") + "x") if captured else ""
        promo_part = f"={promo.upper()}" if promo else ""
        san_move = f"{pt}{cap_part}{FILES[mv['c']]}{8 - mv['r']}{promo_part}"

    s["turn"] = "b" if s["turn"] == "w" else "w"
    opp = "w" if s["turn"] == "b" else "b"
    kp = find_king(s["board"], s["turn"])
    in_check = bool(kp and is_attacked(s["board"], kp[0], kp[1], opp))
    any_moves = has_any_move(s["board"], s["turn"], s["castling"], s["ep"])

    if not any_moves:
        s["game_over"] = True
        if in_check:
            san_move += "#"
            winner = "Brancas" if opp == "w" else "Pretas"
            s["status"] = f"Xeque-mate! Vitória das {winner}."
        else:
            s["status"] = "Empate por afogamento."
    else:
        if in_check:
            san_move += "+"
        s["status"] = f"Vez das {'Brancas' if s['turn'] == 'w' else 'Pretas'}{' — XEQUE!' if in_check else ''}"

    s["san"].append(san_move)


def run_ai_move(s, diff):
    if s["game_over"] or s["turn"] != "b" or s["pending_promo"]:
        return
    candidates = []
    for r in range(8):
        for c in range(8):
            cell = s["board"][r][c]
            if cell and cell["c"] == "b":
                for mv in legal_moves_at(s["board"], r, c, s["castling"], s["ep"]):
                    candidates.append((r, c, mv))
    if not candidates:
        return

    if diff == "Fácil":
        fr, fc, mv = random.choice(candidates)
    else:
        best_score = -1e9
        best_list = []
        for fr, fc, mv in candidates:
            promo = "q" if (s["board"][fr][fc]["t"] == "p" and mv["r"] == 7) else None
            nb, _, _ = apply_raw(s["board"], fr, fc, mv, s["castling"], s["ep"], promo=promo)
            score = eval_board(nb)
            score += random.uniform(-0.9, 0.9) if diff == "Média" else random.uniform(-0.15, 0.15)
            if diff == "Difícil":
                moved = nb[mv["r"]][mv["c"]]
                if moved and is_attacked(nb, mv["r"], mv["c"], "w"):
                    score -= VAL[moved["t"]] * 0.65
            if score > best_score:
                best_score = score
                best_list = [(fr, fc, mv)]
            elif abs(score - best_score) < 1e-6:
                best_list.append((fr, fc, mv))
        fr, fc, mv = random.choice(best_list)

    promo = "q" if (s["board"][fr][fc]["t"] == "p" and mv["r"] == 7) else None
    execute_move(s, fr, fc, mv, promo=promo)


init_state()
s = st.session_state.chess_state

col_board, col_side = st.columns([2.2, 1.15], gap="large")

with col_side:
    st.title("♟️ Chess Arena")
    mode = st.selectbox("Modo", ["Contra IA", "2 Jogadores"], index=0)
    diff = st.selectbox("Dificuldade da IA", ["Fácil", "Média", "Difícil"], index=1, disabled=(mode != "Contra IA"))

    c_new, c_undo, c_flip = st.columns(3)
    with c_new:
        if st.button("Novo", use_container_width=True):
            st.session_state.chess_state = {
                "board": initial_board(),
                "turn": "w",
                "castling": {"wK": True, "wQ": True, "bK": True, "bQ": True},
                "ep": None,
                "selected": None,
                "last_move": None,
                "cap_w": [],
                "cap_b": [],
                "history": [],
                "san": [],
                "flipped": s["flipped"],
                "game_over": False,
                "status": "Vez das Brancas",
                "pending_promo": None,
            }
            st.rerun()
    with c_undo:
        if st.button("Desfazer", use_container_width=True, disabled=not s["history"]):
            steps = 2 if (mode == "Contra IA" and len(s["history"]) >= 2 and s["turn"] == "w") else 1
            snap = None
            for _ in range(steps):
                if s["history"]:
                    snap = s["history"].pop()
            if snap:
                restore_snapshot(s, snap)
            st.rerun()
    with c_flip:
        if st.button("Virar", use_container_width=True):
            s["flipped"] = not s["flipped"]
            st.rerun()

    st.info(s["status"])
    st.caption("Capturadas pelas Brancas: " + (" ".join(GLYPHS["b"][t] for t in s["cap_b"]) or "—"))
    st.caption("Capturadas pelas Pretas: " + (" ".join(GLYPHS["w"][t] for t in s["cap_w"]) or "—"))

    if s["pending_promo"]:
        st.warning("Promoção de peão! Escolha uma peça:")
        p_cols = st.columns(4)
        for idx, pt in enumerate(["q", "r", "b", "n"]):
            with p_cols[idx]:
                if
