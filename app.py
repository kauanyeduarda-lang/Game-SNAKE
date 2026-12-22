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

st.markdown(
    """
    <style>
    .block-container {
        max-width: 680px !important;
        padding-top: 1.4rem !important;
        padding-bottom: 2rem !important;
    }
    .hero-banner {
        background: linear-gradient(135deg, #3b1d6e 0%, #701a75 55%, #be185d 100%);
        border: 1px solid rgba(255, 255, 255, 0.22);
        border-radius: 18px;
        padding: 14px 18px;
        margin-bottom: 12px;
        color: #fff;
        box-shadow: 0 12px 28px rgba(24, 9, 53, 0.35);
    }
    .hero-banner h1 {
        margin: 0;
        font-size: 1.55rem;
        line-height: 1.2;
    }
    .hero-banner p {
        margin: 4px 0 0;
        font-size: 0.88rem;
        color: #fce7f3;
    }
    div[data-testid="stHorizontalBlock"] button {
        height: 54px !important;
        font-size: 1.25rem !important;
        font-weight: 800 !important;
        border-radius: 12px !important;
        border: 1px solid rgba(255, 255, 255, 0.16) !important;
        transition: transform 0.08s ease, box-shadow 0.12s ease !important;
    }
    div[data-testid="stHorizontalBlock"] button:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 14px rgba(0, 0, 0, 0.22);
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def find_match_groups(board):
    """Retorna lista de grupos de 3+ gemas iguais: {'cells': set, 'dir': 'h'|'v', 'len': int}."""
    groups = []

    for r in range(ROWS):
        c = 0
        while c < COLS:
            gem = board[r][c]
            if gem is None:
                c += 1
                continue
            end = c + 1
            while end < COLS and board[r][end] == gem:
                end += 1
            length = end - c
            if length >= 3:
                groups.append(
                    {
                        "cells": {(r, k) for k in range(c, end)},
                        "dir": "h",
                        "len": length,
                    }
                )
            c = end

    for c in range(COLS):
        r = 0
        while r < ROWS:
            gem = board[r][c]
            if gem is None:
                r += 1
                continue
            end = r + 1
            while end < ROWS and board[end][c] == gem:
                end += 1
            length = end - r
            if length >= 3:
                groups.append(
                    {
                        "cells": {(k, c) for k in range(r, end)},
                        "dir": "v",
                        "len": length,
                    }
                )
            r = end

    return groups


def has_matches(board):
    return len(find_match_groups(board)) > 0


def swap_cells(board, a, b):
    r1, c1 = a
    r2, c2 = b
    board[r1][c1], board[r2][c2] = board[r2][c2], board[r1][c1]


def find_hint(board):
    """Encontra a primeira troca adjacente que gera pelo menos 3 em linha."""
    for r in range(ROWS):
        for c in range(COLS):
            if c + 1 < COLS:
                swap_cells(board, (r, c), (r, c + 1))
                ok = has_matches(board)
                swap_cells(board, (r, c), (r, c + 1))
                if ok:
                    return ((r, c), (r, c + 1))
            if r + 1 < ROWS:
                swap_cells(board, (r, c), (r + 1, c))
                ok = has_matches(board)
                swap_cells(board, (r, c), (r + 1, c))
                if ok:
                    return ((r, c), (r + 1, c))
    return None


def apply_gravity(board):
    for c in range(COLS):
        remaining = [board[r][c] for r in range(ROWS) if board[r][c] is not None]
        missing = ROWS - len(remaining)
        new_col = [random.choice(GEMS) for _ in range(missing)] + remaining
        for r in range(ROWS):
            board[r][c] = new_col[r]


def ensure_playable_board(board):
    """Garante que o tabuleiro tenha pelo menos 1 jogada válida sem travar o loop."""
    if find_hint(board) is not None:
        return
    flat = [cell for row in board for cell in row if cell is not None]
    for _ in range(60):
        random.shuffle(flat)
        candidate = [flat[i * COLS : (i + 1) * COLS] for i in range(ROWS)]
        if not has_matches(candidate) and find_hint(candidate) is not None:
            for r in range(ROWS):
                board[r] = candidate[r]
            return
    # Garantia determinística caso o embaralhamento aleatório não ache um padrão
    board[0][0] = "💎"
    board[0][1] = "🍓"
    board[0][2] = "💎"
    board[1][1] = "💎"
    board[2][1] = "💎"


def create_board():
    for _ in range(100):
        board = [[random.choice(GEMS) for _ in range(COLS)] for _ in range(ROWS)]
        for r in range(ROWS):
            for c in range(COLS):
                forbidden = set()
                if c >= 2 and board[r][c - 1] == board[r][c - 2]:
                    forbidden.add(board[r][c - 1])
                if r >= 2 and board[r - 1][c] == board[r - 2][c]:
                    forbidden.add(board[r - 1][c])
                choices = [g for g in GEMS if g not in forbidden]
                board[r][c] = random.choice(choices or GEMS)
        if not has_matches(board) and find_hint(board) is not None:
            return board
    board = [[random.choice(GEMS) for _ in range(COLS)] for _ in range(ROWS)]
    ensure_playable_board(board)
    return board


def resolve_board_matches(board, initial_swap=None):
    """Resolve combinações e reações em cadeia, aplicando bônus de 4+ e explosões extras."""
    total_cleared = 0
    total_points = 0
    combo = 0
    bonus_notes = []

    while True:
        groups = find_match_groups(board)
        if not groups:
            break

        combo += 1
        to_clear = set()

        for g in groups:
            to_clear.update(g["cells"])
            if g["len"] == 4:
                # Limpa a linha inteira se for match horizontal, ou coluna se vertical
                anchor_r, anchor_c = next(iter(sorted(g["cells"])))
                if g["dir"] == "h":
                    for cc in range(COLS):
                        to_clear.add((anchor_r, cc))
                    bonus_notes.append(f"Linha {anchor_r + 1} limpa!")
                else:
                    for rr in range(ROWS):
                        to_clear.add((rr, anchor_c))
                    bonus_notes.append(f"Coluna {anchor_c + 1} limpa!")
            elif g["len"] >= 5:
                # Explosão em cruz no centro do combo de 5+
                anchor_r, anchor_c = sorted(g["cells"])[g["len"] // 2]
                for rr in range(ROWS):
                    to_clear.add((rr, anchor_c))
                for cc in range(COLS):
                    to_clear.add((anchor_r, cc))
                bonus_notes.append("Super Explosão 5+!")

        if initial_swap and combo == 1:
            r1, c1 = initial_swap[0]
            r2, c2 = initial_swap[1]
            if (r1, c1) in to_clear and (r2, c2) in to_clear:
                bonus_notes.append("Par duplo ativado!")

        total_cleared += len(to_clear)
        total_points += len(to_clear) * 60 * combo

        for r, c in to_clear:
            board[r][c] = None

        apply_gravity(board)

    return total_cleared, total_points, combo, bonus_notes


def start_level(lvl, keep_best=0):
    st.session_state.game = {
        "level": lvl,
        "score": 0,
        "best": keep_best,
        "goal": 800 + (lvl - 1) * 600,
        "moves": max(14, 24 - lvl),
        "board": create_board(),
        "selected": None,
        "hint": None,
        "last_swap": None,
        "last_combo": 0,
        "msg": f"Fase {lvl}: clique em duas gemas vizinhas para combinar 3 ou mais.",
        "status": "playing",
    }


if "game" not in st.session_state:
    start_level(1, keep_best=0)

g = st.session_state.game

st.markdown(
    """
    <div class="hero-banner">
        <h1>💎 Joias do Universo</h1>
        <p>Combine 3+ gemas iguais • 4 em linha limpa linha/coluna • 5+ ativa explosão em cruz</p>
    </div>
    """,
    unsafe_allow_html=True,
)

m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Fase", g["level"])
m2.metric("Pontos", g["score"])
m3.metric("Meta", g["goal"])
m4.metric("Movs", g["moves"])
m5.metric("Recorde", g["best"])

st.progress(min(1.0, g["score"] / max(1, g["goal"])))

c_hint, c_shuf, c_rst = st.columns(3)
if c_hint.button("💡 Dica", use_container_width=True, disabled=g["status"] != "playing"):
    hint = find_hint(g["board"])
    if hint:
        g["hint"] = set(hint)
        p1, p2 = hint
        g["msg"] = f"Dica destacada em 🔵: troque L{p1[0]+1}C{p1[1]+1} com L{p2[0]+1}C{p2[1]+1}."
    else:
        ensure_playable_board(g["board"])
        g["msg"] = "Tabuleiro reorganizado com nova jogada possível."
    st.rerun()

if c_shuf.button("🔀 Embaralhar", use_container_width=True, disabled=g["status"] != "playing"):
    g["board"] = create_board()
    g["selected"] = None
    g["hint"] = None
    g["last_swap"] = None
    g["msg"] = "Novo tabuleiro embaralhado sem travas."
    st.rerun()

if c_rst.button("↻ Reiniciar", use_container_width=True):
    start_level(g["level"], keep_best=g["best"])
    st.rerun()

if g["status"] == "won":
    st.success(f"🎉 Fase {g['level']} concluída! Pontuação: {g['score']}/{g['goal']}")
    if st.button("➡️ Próxima Fase", type="primary", use_container_width=True):
        start_level(g["level"] + 1, keep_best=g["best"])
        st.rerun()
elif g["status"] == "lost":
    st.error(f"Movimentos esgotados ({g['score']}/{g['goal']} pontos).")
    if st.button("🔁 Tentar Novamente", type="primary", use_container_width=True):
        start_level(g["level"], keep_best=g["best"])
        st.rerun()
else:
    extra = f" • Último combo: {g['last_combo']}x" if g["last_combo"] > 0 else ""
    st.info(g["msg"] + extra)

hint_set = g["hint"] or set()
selected = g["selected"]
last_swap_set = set(g["last_swap"]) if g["last_swap"] else set()

for r in range(ROWS):
    row_cols = st.columns(COLS, gap="small")
    for c in range(COLS):
        gem = g["board"][r][c]
        pos = (r, c)
        is_sel = selected == pos
        is_hint = pos in hint_set
        is_last = pos in last_swap_set

        if is_sel:
            label = f"🟨{gem}"
        elif is_hint:
            label = f"🔵{gem}"
        elif is_last:
            label = f"✨{gem}"
        else:
            label = gem

        with row_cols[c]:
            if st.button(
                label,
                key=f"gem_{r}_{c}",
                use_container_width=True,
                disabled=g["status"] != "playing",
            ):
                if selected is None:
                    g["selected"] = pos
                    g["msg"] = f"Selecionado L{r+1}C{c+1}. Clique em uma gema vizinha."
                elif selected == pos:
                    g["selected"] = None
                    g["msg"] = "Seleção cancelada."
                else:
                    r1, c1 = selected
                    if abs(r1 - r) + abs(c1 - c) == 1:
                        swap_cells(g["board"], (r1, c1), pos)
                        if has_matches(g["board"]):
                            cleared, pts, combo, notes = resolve_board_matches(
                                g["board"], initial_swap=((r1, c1), pos)
                            )
                            g["score"] += pts
                            g["best"] = max(g["best"], g["score"])
                            g["moves"] -= 1
                            g["last_combo"] = combo
                            g["last_swap"] = ((r1, c1), pos)
                            g["selected"] = None
                            g["hint"] = None

                            note_txt = f" ({', '.join(notes)})" if notes else ""
                            g["msg"] = f"+{pts} pts! {cleared} gemas removidas em {combo}x{note_txt}."

                            if g["score"] >= g["goal"]:
                                g["status"] = "won"
                            elif g["moves"] <= 0:
                                g["status"] = "lost"
                            else:
                                ensure_playable_board(g["board"])
                        else:
                            # Desfaz a troca inválida e mantém o novo clique selecionado
                            swap_cells(g["board"], (r1, c1), pos)
                            g["selected"] = pos
                            g["msg"] = "Sem combinação de 3+ nessa troca. Tente outra vizinha."
                    else:
                        g["selected"] = pos
                        g["msg"] = f"Novo foco em L{r+1}C{c+1}. Escolha uma casa adjacente."
                st.rerun()
