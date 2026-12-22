import random
import streamlit as st

st.set_page_config(
    page_title="Ashenmere ASCII",
    page_icon="⚔️",
    layout="centered",
)

MAP_W = 19
MAP_H = 11

TEMPLATES = [
    [
        "###################",
        "#..@.....#......>.#",
        "#..###...#..M.....#",
        "#........#........#",
        "#....!....####....#",
        "#.................#",
        "#..####...#...$...#",
        "#.....#...#.......#",
        "#..M..#...###.###.#",
        "#.................#",
        "###################",
    ],
    [
        "###################",
        "#@.......#......>.#",
        "#..###...#..M.....#",
        "#..#.....#........#",
        "#..#..$..###..!###",
        "#.................#",
        "#..###...M...###..#",
        "#....#.......#....#",
        "#....###...###..M.#",
        "#.................#",
        "###################",
    ],
    [
        "###################",
        "#@..#.....$.....>.#",
        "#...#..####..#....#",
        "#...#........#..M.#",
        "#..###..M..###....#",
        "#.................#",
        "#..#..####..#..!..#",
        "#..#.....#........#",
        "#..M.....#..###...#",
        "#........$........#",
        "###################",
    ],
]

WALLS = {"#"}


def make_run_state(floor=1, hp=24, max_hp=24, atk=6, gold=0, potions=1, kills=0):
    tpl = TEMPLATES[(floor - 1) % len(TEMPLATES)]
    grid = []
    enemies = {}
    player = [1, 1]

    for y, row in enumerate(tpl):
        line = []
        for x, ch in enumerate(row):
            if ch == "@":
                player = [x, y]
                line.append(".")
            elif ch == "M":
                line.append(".")
                enemies[(x, y)] = {
                    "name": "Goblin das Cinzas" if floor % 2 else "Espectro",
                    "hp": 8 + floor * 4,
                    "atk": 2 + floor,
                    "xp_gold": 12 + floor * 6,
                }
            else:
                line.append(ch)
        grid.append(line)

    return {
        "floor": floor,
        "grid": grid,
        "player": player,
        "enemies": enemies,
        "hp": hp,
        "max_hp": max_hp,
        "atk": atk,
        "gold": gold,
        "potions": potions,
        "kills": kills,
        "status": "playing",
        "log": [f"Você desceu ao andar {floor} de Ashenmere."],
    }


def ensure_state():
    if "ashen_game" not in st.session_state or not isinstance(st.session_state.ashen_game, dict):
        st.session_state.ashen_game = make_run_state()
        return
    g = st.session_state.ashen_game
    defaults = make_run_state()
    for k, v in defaults.items():
        if k not in g:
            g[k] = v


def push_log(g, text):
    g["log"].append(text)
    g["log"] = g["log"][-6:]


def move_player(g, dx, dy):
    if g["status"] != "playing":
        return

    px, py = g["player"]
    nx, ny = px + dx, py + dy
    if not (0 <= nx < MAP_W and 0 <= ny < MAP_H):
        return

    tile = g["grid"][ny][nx]
    if tile in WALLS:
        push_log(g, "A muralha bloqueia o caminho.")
        return

    enemy = g["enemies"].get((nx, ny))
    if enemy:
        dmg = max(1, g["atk"] + random.randint(-1, 2))
        enemy["hp"] -= dmg
        push_log(g, f"Você acertou {enemy['name']} por {dmg} de dano.")

        if enemy["hp"] <= 0:
            del g["enemies"][(nx, ny)]
            g["gold"] += enemy["xp_gold"]
            g["kills"] += 1
            push_log(g, f"{enemy['name']} derrotado! +{enemy['xp_gold']} ouro.")
            g["player"] = [nx, ny]
        else:
            edmg = max(1, enemy["atk"] + random.randint(-1, 1))
            g["hp"] -= edmg
            push_log(g, f"{enemy['name']} revidou com {edmg} de dano.")
            if g["hp"] <= 0:
                g["hp"] = 0
                g["status"] = "dead"
                push_log(g, "Você caiu em Ashenmere.")
        return

    g["player"] = [nx, ny]

    if tile == "!":
        g["potions"] += 1
        g["grid"][ny][nx] = "."
        push_log(g, "Você pegou uma poção (+1).")
    elif tile == "$":
        loot = 15 + g["floor"] * 5
        g["gold"] += loot
        g["grid"][ny][nx] = "."
        push_log(g, f"Baú aberto: +{loot} ouro.")
    elif tile == ">":
        if g["floor"] >= 3:
            g["status"] = "victory"
            push_log(g, "Você escapou das ruínas de Ashenmere!")
        else:
            next_floor = g["floor"] + 1
            bonus_hp = min(g["max_hp"], g["hp"] + 6)
            st.session_state.ashen_game = make_run_state(
                floor=next_floor,
                hp=bonus_hp,
                max_hp=g["max_hp"] + 2,
                atk=g["atk"] + 1,
                gold=g["gold"],
                potions=g["potions"],
                kills=g["kills"],
            )
            push_log(st.session_state.ashen_game, "Você recuperou 6 HP ao descer.")
        return

    # Turno simples dos monstros adjacentes
    for (ex, ey), enemy in list(g["enemies"].items()):
        dist = abs(ex - g["player"][0]) + abs(ey - g["player"][1])
        if dist == 1:
            edmg = max(1, enemy["atk"] - 1)
            g["hp"] -= edmg
            push_log(g, f"{enemy['name']} atacou das sombras (-{edmg} HP).")
            if g["hp"] <= 0:
                g["hp"] = 0
                g["status"] = "dead"
                push_log(g, "Você caiu em Ashenmere.")
                break


def use_potion(g):
    if g["status"] != "playing" or g["potions"] <= 0:
        return
    g["potions"] -= 1
    healed = min(g["max_hp"] - g["hp"], 12)
    g["hp"] += healed
    push_log(g, f"Poção usada: +{healed} HP.")


def render_map(g):
    px, py = g["player"]
    lines = []
    for y in range(MAP_H):
        chars = []
        for x in range(MAP_W):
            if [x, y] == [px, py]:
                chars.append("@")
            elif (x, y) in g["enemies"]:
                chars.append("M")
            else:
                chars.append(g["grid"][y][x])
        lines.append(" ".join(chars))
    return "\n".join(lines)


ensure_state()
g = st.session_state.ashen_game

st.title("⚔️ Ashenmere ASCII")
st.caption("@ Você • M Monstro • ! Poção • $ Ouro • > Escada • # Muralha")

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Andar", f"{g['floor']}/3")
c2.metric("HP", f"{g['hp']}/{g['max_hp']}")
c3.metric("ATK", g["atk"])
c4.metric("Ouro", g["gold"])
c5.metric("Poções", g["potions"])

st.code(render_map(g), language="text")

if g["status"] == "dead":
    st.error("Fim de jogo: você foi derrotado.")
elif g["status"] == "victory":
    st.success(f"Vitória! Você concluiu Ashenmere com {g['gold']} de ouro e {g['kills']} abates.")

pad_l, pad_c, pad_r = st.columns([1, 1.3, 1])
with pad_c:
    if st.button("⬆️ Norte", use_container_width=True, disabled=g["status"] != "playing"):
        move_player(g, 0, -1)
        st.rerun()

    m1, m2, m3 = st.columns(3)
    if m1.button("⬅️", use_container_width=True, disabled=g["status"] != "playing"):
        move_player(g, -1, 0)
        st.rerun()
    if m2.button("🧪", help="Usar poção", use_container_width=True, disabled=g["status"] != "playing" or g["potions"] <= 0):
        use_potion(g)
        st.rerun()
    if m3.button("➡️", use_container_width=True, disabled=g["status"] != "playing"):
        move_player(g, 1, 0)
        st.rerun()

    if st.button("⬇️ Sul", use_container_width=True, disabled=g["status"] != "playing"):
        move_player(g, 0, 1)
        st.rerun()

if st.button("🔄 Nova Run", use_container_width=True):
    st.session_state.ashen_game = make_run_state()
    st.rerun()

st.subheader("Registro")
for entry in reversed(g["log"]):
    st.write(f"• {entry}")
