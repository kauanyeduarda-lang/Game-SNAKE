"""
Jogo Labirinto das Cobrinhas (Single-File Streamlit + pygame-ce)
Inicia imediatamente ao abrir, pronto para deploy no GitHub / Streamlit.
"""

import base64
import json
import os
import streamlit as st
import streamlit.components.v1 as components

# Configura pygame-ce em modo headless para ambientes sem janela gráfica nativa
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

try:
    import pygame

    PYGAME_AVAILABLE = True
    pygame.init()
except Exception:
    PYGAME_AVAILABLE = False

st.set_page_config(
    page_title="Labirinto das Cobrinhas",
    page_icon="🐍",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1.0rem;
            padding-bottom: 1.0rem;
            max-width: 780px;
        }
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        body { background-color: #0f172a; }
    </style>
    """,
    unsafe_allow_html=True,
)


def gerar_config_jogo() -> dict:
    """Usa pygame-ce no backend para gerar e validar cores RGB/Hex do jogo."""
    paletas_base = [
        {"nome": "Esmeralda", "rgb": (16, 185, 129), "sec_rgb": (5, 150, 105)},
        {"nome": "Cobalto", "rgb": (59, 130, 246), "sec_rgb": (29, 78, 216)},
        {"nome": "Ametista", "rgb": (168, 85, 247), "sec_rgb": (126, 34, 206)},
        {"nome": "Rubi", "rgb": (244, 63, 94), "sec_rgb": (190, 18, 60)},
        {"nome": "Ouro Solar", "rgb": (245, 158, 11), "sec_rgb": (217, 119, 6)},
        {"nome": "Turquesa", "rgb": (6, 182, 212), "sec_rgb": (14, 116, 144)},
    ]

    paletas = []
    for p in paletas_base:
        if PYGAME_AVAILABLE:
            c1 = pygame.Color(*p["rgb"])
            c2 = pygame.Color(*p["sec_rgb"])
            hex1 = f"#{c1.r:02x}{c1.g:02x}{c1.b:02x}"
            hex2 = f"#{c2.r:02x}{c2.g:02x}{c2.b:02x}"
        else:
            hex1 = "#{:02x}{:02x}{:02x}".format(*p["rgb"])
            hex2 = "#{:02x}{:02x}{:02x}".format(*p["sec_rgb"])
        paletas.append({"nome": p["nome"], "cor1": hex1, "cor2": hex2})

    return {
        "paletas": paletas,
        "skins": ["Clássica", "Listrada", "Escamas", "Neon Glow"],
        "acessorios": ["Nenhum", "Laço", "Roupinha", "Boné", "Rostinho"],
        "frutas": [
            {"nome": "Maçã", "emoji": "🍎"},
            {"nome": "Banana", "emoji": "🍌"},
            {"nome": "Morango", "emoji": "🍓"},
            {"nome": "Uva", "emoji": "🍇"},
            {"nome": "Laranja", "emoji": "🍊"},
            {"nome": "Melancia", "emoji": "🍉"},
            {"nome": "Cereja", "emoji": "🍒"},
            {"nome": "Abacaxi", "emoji": "🍍"},
        ],
    }


def montar_html_jogo(config_json: str) -> str:
    """Monta o HTML/CSS/JS do jogo sem conflito de aspas ou barras."""
    linhas = [
        "<!DOCTYPE html>",
        "<html lang='pt-BR'>",
        "<head>",
        "<meta charset='UTF-8' />",
        "<meta name='viewport' content='width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no' />",
        "<style>",
        "* { box-sizing: border-box; margin: 0; padding: 0; user-select: none; -webkit-user-select: none; }",
        "body { background: #0f172a; color: #f8fafc; font-family: system-ui, -apple-system, sans-serif; display: flex; flex-direction: column; align-items: center; padding: 8px; overflow: hidden; }",
        ".hud { width: 100%; max-width: 680px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; background: #1e293b; padding: 10px 14px; border-radius: 12px 12px 0 0; border: 1px solid #334155; border-bottom: none; font-size: 13px; }",
        ".hud-group { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }",
        ".badge { background: #0f172a; padding: 4px 10px; border-radius: 8px; border: 1px solid #334155; font-weight: 600; }",
        ".badge span { color: #38bdf8; }",
        ".canvas-wrapper { position: relative; width: 100%; max-width: 680px; aspect-ratio: 4 / 3; background: #020617; border: 2px solid #334155; border-radius: 0 0 12px 12px; overflow: hidden; touch-action: none; }",
        "canvas { width: 100%; height: 100%; display: block; cursor: crosshair; }",
        ".overlay { position: absolute; inset: 0; background: rgba(2, 6, 23, 0.82); display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; padding: 20px; }",
        ".hidden { display: none !important; }",
        ".overlay h1 { font-size: clamp
