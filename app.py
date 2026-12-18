import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Flappy Cat",
    page_icon="🐱",
    layout="centered",
)

HTML_GAME = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>Flappy Cat</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }
    html, body {
      width: 100%; height: 100%; overflow: hidden;
      background: #0f172a; color: #f8fafc;
      font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      display: flex; align-items: center; justify-content: center;
    }
    .wrap {
      position: relative;
      width: 100%; max-width: 420px;
      aspect-ratio: 3 / 4;
      border-radius: 18px;
      overflow: hidden;
      box-shadow: 0 20px 50px rgba(0, 0, 0, 0.55);
      border: 2px solid rgba(255, 255, 255, 0.14);
      background: #38bdf8;
    }
    canvas {
      display: block;
      width: 100%;
      height: 100%;
      cursor: pointer;
      touch-action: manipulation;
    }
    .hud-center {
      position: absolute; top: 10px; left: 50%; transform: translateX(-50%);
      display: flex; flex-direction: column; align-items: center; gap: 3px;
      pointer-events: none; z-index: 6;
    }
    .score-pill {
      font-size: 2.1rem; line-height: 1; font-weight: 900; color: #fff;
      text-shadow: 0 3px 0 rgba(0,0,0,0.5), 0 0 14px rgba(0,0,0,0.3);
      transition: transform 0.14s ease, color 0.14s ease;
    }
    .score-pill.bump {
      transform: scale(1.26);
      color: #fef08a;
    }
    .level-pill {
      font-size: 0.72rem; font-weight: 800; color: #fef3c7;
      background: rgba(15, 23, 42, 0.62);
      border: 1px solid rgba(254, 240, 138, 0.4);
      border-radius: 999px; padding: 3px 10px;
      backdrop-filter: blur(4px);
      white-space: nowrap;
    }
    .btn-sound {
      position: absolute; top: 12px; right: 12px; z-index: 7;
      border: 0; border-radius: 10px; padding: 6px 9px;
      background: rgba(15, 23, 42, 0.58); color: #fff;
      font-size: 0.8rem; font-weight: 700; cursor: pointer;
      backdrop-filter: blur(4px);
    }
    .overlay {
      position: absolute; inset: 0; z-index: 10;
      display: flex; flex-direction: column; align-items: center; justify-content: center;
      background: rgba(15, 23, 42, 0.42);
      padding: 20px; text-align: center;
      backdrop-filter: blur(2px);
    }
    .overlay.hidden { display: none; }
    .card {
      background: rgba(255, 251, 235, 0.96);
      color: #1e293b;
      border: 3px solid #d97706;
      border-radius: 18px;
      padding: 20px 22px;
      width: 100%; max-width: 290px;
      box-shadow: 0 12px 30px rgba(0,0,0,0.3);
    }
    h1 { font-size: 1.65rem; margin-bottom: 6px; color: #0f172a; }
    .sub { font-size: 0.9rem; color: #475569; margin-
