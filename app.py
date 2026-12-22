import random
import streamlit as st

st.set_page_config(
    page_title="Joias do Universo — Match-3",
    page_icon="💎",
    layout="centered",
)

ROWS = 8
COLS = 8
GEMS = ["💎", "🍓", "🍊", "🍋", "🍇", "🍀"]


def new_board():
    board = [[random.choice(GEMS) for _ in range(COLS)] for _ in range(ROWS)]
    # Evita combinações prontas na abertura
    for r in range(ROWS):
        for c in range(COLS):
            forbidden = set()
            if c >= 2 and board[r][c - 1] == board[r][c - 2]:
                forbidden.add(board[r][c - 1])
            if r >= 2 and board[r - 1][c] == board[r - 2][c]:
                forbidden.add(board[r - 1][c])
            options = [g for g in GEMS if g not in forbidden]
            if options:
                board[r][c] = random.choice(options)
    if not find_hint(board):
        board[0][0] = board[0][2] = "💎"
        board[0][1] = "🍓"
    return board


def find_matches(board):
    matched = set()
    for r in range(ROWS):
        run = 1
        for c in range(1, COLS + 1):
            if c < COLS and board[r][c] == board[r][c - 1] and board[r][c] is not None:
                run += 1
            else:
                if run >= 3:
                    for k in range(c - run, c):
                        matched.add((r, k))
                run = 1

    for c in range(COLS):
        run = 1
        for r in range(1, ROWS + 1):
            if r < ROWS and board[r][c] == board[r - 1][c] and board[r][c] is not None:
                run += 1
            else:
                if run >= 3:
                    for k in range(r - run, r):
                        matched.add((k, c))
                run = 1
    return matched


def apply_gravity(board):
    for c in range(COLS):
        stack = [board[r][c] for r in range(ROWS) if board[r][c] is not None]
        missing = ROWS - len(stack)
        new_col = [random.choice(GEMS) for _ in range(missing)] + stack
        for r in range(ROWS):
            board[r][c] = new_col[r]


def resolve_cascades(board):
    total_cleared = 0
    combo = 0
    points = 0
    while True:
        matches = find_matches(board)
        if not matches:
            break
        combo += 1
        total_cleared += len(matches)
        points += len(matches) * 50 * combo
        for r, c in matches:
            board[r][c] = None
        apply_gravity(board)
    return total_cleared, points, combo


def swap(board, a, b):
    r1, c1 = a
    r2, c2 = b
    board[r1][c1], board[r2][c2] = board[r2][c2], board[r1][c1]


def find_hint(board):
    for r in range(ROWS):
        for c in range(COLS):
            if c + 1 < COLS:
                swap(board, (r, c), (r, c + 1))
                ok = bool(find_matches(board))
                swap(board, (r, c), (r, c + 1))
                if ok:
                    return ((r, c), (r, c + 1))
            if r + 1 < ROWS:
                swap(board, (r, c), (r + 1, c))
                ok = bool(find_matches(board))
                swap(board, (r, c), (r + 1, c))
                if ok:
                    return ((r, c), (r + 1, c))
    return None


def start_level(lvl):
    st.session_state.game = {
        "level": lvl,
        "score": 0,
        "goal": 700 + (lvl - 1) * 500,
        "moves": max(14, 24 - lvl),
        "board": new_board(),
        "selected": None,
        "hint": None,
        "last_combo": 0,
        "msg": f"Fase {lvl}: clique em duas gemas vizinhas para combinar 3+.",
        "status": "playing",  # playing | won | lost
    }


if "game" not in st.session_state:
    start_level(1)

g = st.session_state.game

st.title("💎 Joias do Universo")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Fase", g["level"])
c2.metric("Pontos", g["score"])
c3.metric("Meta", g["goal"])
c4.metric("Movimentos", g["moves"])

progress = min(1.0, g["score"] / max(1, g["goal"]))
st.progress(progress)

a1, a2, a3 = st.columns(3)
if a1.button("💡 Dica", use_container_width=True, disabled=g["status"] != "playing"):
    hint = find_hint(g["board"])
    if hint:
        g["hint"] = set(hint)
        p1, p2 = hint
        g["msg"] = f"Dica: troque ({p1[0] + 1},{p1[1] + 1}) com ({p2[0] + 1},{p2[1] + 1})."
    else:
        random.shuffle(g["board"])
        apply_gravity(g["board"])
        g["msg"] = "Sem jogadas: tabuleiro embaralhado."
    st.rerun()

if a2.button("🔀 Embaralhar", use_container_width=True, disabled=g["status"] != "playing"):
    flat = [cell for row in g["board"] for cell in row]
    random.shuffle(flat)
    g["board"] = [flat[i * COLS : (i + 1) * COLS] for i in range(ROWS)]
    resolve_cascades(g["board"])
    g["selected"] = None
    g["hint"] = None
    g["msg"] = "Tabuleiro embaralhado."
    st.rerun()

if a3.button("↻ Reiniciar Fase", use_container_width=True):
    start_level(g["level"])
    st.rerun()

st.info(g["msg"])

if g["status"] == "won":
    st.success(f"Fase {g['level']} concluída com {g['score']} pontos!")
    if st.button("➡️ Próxima Fase", type="primary", use_container_width=True):
        start_level(g["level"] + 1)
        st.rerun()
elif g["status"] == "lost":
    st.error(f"Movimentos esgotados ({g['score']}/{g['goal']} pontos).")
    if st.button("🔁 Tentar Novamente", type="primary", use_container_width=True):
        start_level(g["level"])
        st.rerun()

hint_set = g["hint"] or set()
selected = g["selected"]

for r in range(ROWS):
    cols = st.columns(COLS, gap="small")
    for c in range(COLS):
        gem = g["board"][r][c]
        is_sel = selected == (r, c)
        is_hint = (r, c) in hint_set
        prefix = "🟨" if is_sel else ("🔵" if is_hint else "")
        label = f"{prefix}{gem}" if prefix else gem

        with cols[c]:
            if st.button(
                label,
                key=f"cell_{r}_{c}",
                use_container_width=True,
                disabled=g["status"] != "playing",
            ):
                if selected is None:
                    g["selected"] = (r, c)
                    g["msg"] = "Agora clique em uma gema vizinha."
                elif selected == (r, c):
                    g["selected"] = None
                    g["msg"] = "Seleção cancelada."
                else:
                    r1, c1 = selected
                    if abs(r1 - r) + abs(c1 - c) == 1:
                        swap(g["board"], (r1, c1), (r, c))
                        if find_matches(g["board"]):
                            cleared, pts, combo = resolve_cascades(g["board"])
                            g["score"] += pts
                            g["moves"] -= 1
                            g["last_combo"] = combo
                            g["selected"] = None
                            g["hint"] = None
                            g["msg"] = f"+{pts} pts ({cleared} gemas, combo {combo}x)."

                            if g["score"] >= g["goal"]:
                                g["status"] = "won"
                            elif g["moves"] <= 0:
                                g["status"] = "lost"
                            elif not find_hint(g["board"]):
                                flat = [x for row in g["board"] for x in row]
                                random.shuffle(flat)
                                g["board"] = [flat[i * COLS : (i + 1) * COLS] for i in range(ROWS)]
                                g["msg"] += " Sem jogadas: tabuleiro embaralhado."
                        else:
                            swap(g["board"], (r1, c1), (r, c))
                            g["selected"] = (r, c)
                            g["msg"] = "Essa troca não forma combinação de 3+."
                    else:
                        g["selected"] = (r, c)
                        g["msg"] = "Selecione uma gema vizinha (cima, baixo, esquerda ou direita)."
                st.rerun()
