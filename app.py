def renderizar_tabuleiro_tocavel(img: Image.Image) -> None:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")

    components.html(
        f"""
        <div style="display:flex;justify-content:center;width:100%;">
          <img id="boardImg" src="data:image/png;base64,{b64}"
               style="width:100%;max-width:{BOARD_SIZE}px;aspect-ratio:{BOARD_SIZE}/{BOARD_SIZE + HUD_H};cursor:pointer;border-radius:10px;touch-action:manipulation;" />
        </div>
        <script>
        (function() {{
            const img = document.getElementById('boardImg');
            if (!img) return;
            img.addEventListener('click', (e) => {{
                const rect = img.getBoundingClientRect();
                const scaleX = {BOARD_SIZE} / rect.width;
                const scaleY = {BOARD_SIZE + HUD_H} / rect.height;
                const x = (e.clientX - rect.left) * scaleX;
                const y = (e.clientY - rect.top) * scaleY;
                if (y < {HUD_H}) return;
                const col = Math.floor(x / {CELL});
                const row = Math.floor((y - {HUD_H}) / {CELL});
                if (row >= 0 && row < 8 && col >= 0 && col < 8) {{
                    const url = new URL(window.parent.location.href);
                    url.searchParams.set('casa', row + '_' + col + '_' + Date.now());
                    window.parent.location.href = url.toString();
                }}
            }});
        }})();
        </script>
        """,
        height=560,
    )
