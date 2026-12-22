from __future__ import annotations

import json
import math
import os
import random
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import pygame
from PIL import Image, ImageOps

# ==============================================================================
# CONFIGURAÇÕES E CONSTANTES
# ==============================================================================
BASE_DIR = Path(__file__).resolve().parent
PHOTOS_DIR = BASE_DIR / "fotos"
MUSIC_DIR = BASE_DIR / "musicas"
CAPTIONS_FILE = PHOTOS_DIR / "legendas.json"

SUPPORTED_EXTS = {".jpg", ".jpeg", ".png", ".webp"}

WIDTH, HEIGHT = 1280, 720
FPS = 60
WORLD_W, WORLD_H = 2600, 1800

INTRO_TEXT = (
    "Olá, Kauan... preparei um lugar especial para você. "
    "Cada detalhe deste universo guarda um pedacinho do meu coração."
)

FINAL_TEXT = (
    "Entre tantos caminhos, tantos encontros e tantos universos possíveis, "
    "eu escolheria você novamente. Obrigada por fazer parte da minha vida. "
    "Você é uma das partes mais bonitas da minha história. Eu te amo!"
)

PALETTE = {
    "bg_dark": (8, 7, 18),
    "purple_glow": (128, 64, 210),
    "pink_glow": (245, 110, 195),
    "blue_glow": (80, 175, 255),
    "lilac": (198, 162, 255),
    "text": (244, 238, 255),
    "muted": (165, 152, 196),
}


# ==============================================================================
# UTILITÁRIOS VISUAIS E DE TEXTO
# ==============================================================================
class Typewriter:
    def __init__(self, text: str, cps: float = 34.0) -> None:
        self.text = text
        self.cps = cps
        self.elapsed = 0.0

    def reset(self, text: str | None = None) -> None:
        if text is not None:
            self.text = text
        self.elapsed = 0.0

    def update(self, dt: float) -> None:
        self.elapsed += dt

    @property
    def current_text(self) -> str:
        count = min(len(self.text), int(self.elapsed * self.cps))
        return self.text[:count]

    @property
    def finished(self) -> bool:
        return int(self.elapsed * self.cps) >= len(self.text)


def draw_wrapped_text(
    surface: pygame.Surface,
    text: str,
    font: pygame.font.Font,
    color: tuple[int, int, int],
    rect: pygame.Rect,
    align: str = "center",
    line_spacing: int = 8,
) -> None:
    words = text.split(" ")
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if font.size(candidate)[0] <= rect.width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)

    total_h = len(lines) * (font.get_linesize() + line_spacing)
    y = rect.centery - total_h // 2 if align == "center" else rect.y
    for line in lines:
        surf = font.render(line, True, color)
        if align == "center":
            x = rect.centerx - surf.get_width() // 2
        else:
            x = rect.x
        surface.blit(surf, (x, y))
        y += font.get_linesize() + line_spacing


def make_glow_sprite(radius: int, color: tuple[int, int, int], intensity: float = 0.55) -> pygame.Surface:
    size = radius * 2
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    for r in range(radius, 0, -2):
        ratio = r / radius
        alpha = int(255 * intensity * (ratio ** 2.2))
        pygame.draw.circle(surf, (*color, min(255, alpha)), (radius, radius), r)
    return surf


# ==============================================================================
# GERENCIAMENTO DE RECURSOS (FOTOS REAIS E MÚSICA AUTORIZADA)
# ==============================================================================
@dataclass
class PhotoItem:
    filename: str
    caption: str
    surface: pygame.Surface
    thumb: pygame.Surface


class AssetManager:
    def __init__(self) -> None:
        self.photos: list[PhotoItem] = []
        self.music_path: Path | None = None
        self.error_log: list[str] = []

    def load_all(self) -> None:
        self.photos.clear()
        self.error_log.clear()
        PHOTOS_DIR.mkdir(parents=True, exist_ok=True)
        MUSIC_DIR.mkdir(parents=True, exist_ok=True)

        captions = self._load_captions()
        files = sorted(
            p for p in PHOTOS_DIR.iterdir()
            if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS
        )

        for path in files:
            try:
                with Image.open(path) as img:
                    img = ImageOps.exif_transpose(img).convert("RGBA")
                    surf = pygame.image.frombuffer(img.tobytes(), img.size, "RGBA").convert_alpha()
                thumb = self._scale_fit(surf, 132, 132)
                caption = captions.get(path.name, path.stem.replace("_", " ").replace("-", " ").title())
                self.photos.append(PhotoItem(path.name, caption, surf, thumb))
            except Exception as exc:
                self.error_log.append(f"Foto '{path.name}' ignorada: {exc}")

        self.music_path = self._find_music()

    def _load_captions(self) -> dict[str, str]:
        if not CAPTIONS_FILE.exists():
            return {}
        try:
            data = json.loads(CAPTIONS_FILE.read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else {}
        except Exception as exc:
            self.error_log.append(f"legendas.json inválido: {exc}")
            return {}

    def _find_music(self) -> Path | None:
        preferred = ["baby_boy", "baby-boy", "baby boy"]
        audio_exts = {".mp3", ".ogg", ".wav"}
        candidates = [
            p for p in MUSIC_DIR.iterdir()
            if p.is_file() and p.suffix.lower() in audio_exts
        ]
        if not candidates:
            return None
        for name in preferred:
            for p in candidates:
                if name in p.stem.lower():
                    return p
        return sorted(candidates)[0]

    @staticmethod
    def _scale_fit(surf: pygame.Surface, max_w: int, max_h: int) -> pygame.Surface:
        w, h = surf.get_size()
        if w == 0 or h == 0:
            return pygame.Surface((max_w, max_h), pygame.SRCALPHA)
        scale = min(max_w / w, max_h / h)
        nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
        return pygame.transform.smoothscale(surf, (nw, nh))


class AudioController:
    def __init__(self, music_path: Path | None) -> None:
        self.music_path = music_path
        self.volume = 0.65
        self.playing = False
        self.available = False
        self.status = "Sem arquivo em musicas/"

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            if music_path and music_path.exists():
                pygame.mixer.music.load(str(music_path))
                pygame.mixer.music.set_volume(self.volume)
                self.available = True
                self.status = music_path.name
        except Exception as exc:
            self.status = f"Áudio indisponível: {exc}"

    def play(self) -> None:
        if not self.available:
            return
        try:
            if pygame.mixer.music.get_busy():
                pygame.mixer.music.unpause()
            else:
                pygame.mixer.music.play(-1)
            self.playing = True
        except Exception:
            self.playing = False

    def pause(self) -> None:
        if not self.available:
            return
        try:
            pygame.mixer.music.pause()
            self.playing = False
        except Exception:
            pass

    def toggle(self) -> None:
        if self.playing:
            self.pause()
        else:
            self.play()

    def set_volume(self, value: float) -> None:
        self.volume = max(0.0, min(1.0, value))
        if self.available:
            try:
                pygame.mixer.music.set_volume(self.volume)
            except Exception:
                pass


# ==============================================================================
# ENTIDADES E PARTÍCULAS
# ==============================================================================
@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    radius: float
    color: tuple[int, int, int]
    phase: float


class ParticleSystem:
    def __init__(self, count: int = 180) -> None:
        colors = [
            PALETTE["pink_glow"],
            PALETTE["purple_glow"],
            PALETTE["blue_glow"],
            PALETTE["lilac"],
        ]
        self.items = [
            Particle(
                x=random.uniform(0, WORLD_W),
                y=random.uniform(0, WORLD_H),
                vx=random.uniform(-14, 14),
                vy=random.uniform(-12, 12),
                radius=random.uniform(1.8, 4.2),
                color=random.choice(colors),
                phase=random.uniform(0, math.tau),
            )
            for _ in range(count)
        ]

    def update(self, dt: float, t: float) -> None:
        for p in self.items:
            p.x = (p.x + (p.vx + math.sin(t * 0.9 + p.phase) * 10) * dt) % WORLD_W
            p.y = (p.y + (p.vy + math.cos(t * 0.8 + p.phase) * 10) * dt) % WORLD_H

    def draw(self, surface: pygame.Surface, cam_x: float, cam_y: float, t: float) -> None:
        for p in self.items:
            sx = int(p.x - cam_x)
            sy = int(p.y - cam_y)
            if -40 <= sx <= WIDTH + 40 and -40 <= sy <= HEIGHT + 40:
                pulse = 0.45 + 0.55 * math.sin(t * 3.2 + p.phase)
                alpha = int(210 * pulse)
                s = pygame.Surface((int(p.radius * 6), int(p.radius * 6)), pygame.SRCALPHA)
                c = s.get_width() // 2
                pygame.draw.circle(s, (*p.color, alpha // 3), (c, c), c)
                pygame.draw.circle(s, (*p.color, alpha), (c, c), max(1, int(p.radius * pulse)))
                surface.blit(s, (sx - c, sy - c), special_flags=pygame.BLEND_RGBA_ADD)


@dataclass
class Crystal:
    key: str
    title: str
    x: float
    y: float
    color: tuple[int, int, int]
    discovered: bool = False


class Player:
    def __init__(self, x: float, y: float) -> None:
        self.x = x
        self.y = y
        self.speed = 290.0
        self.radius = 18
        self.walk_phase = 0.0
        self.facing = 1

    def move(self, dx: float, dy: float, dt: float) -> None:
        length = math.hypot(dx, dy)
        if length > 1e-4:
            dx /= length
            dy /= length
            self.x = max(120, min(WORLD_W - 120, self.x + dx * self.speed * dt))
            self.y = max(120, min(WORLD_H - 120, self.y + dy * self.speed * dt))
            self.walk_phase += dt * 11.0
            if abs(dx) > 0.05:
                self.facing = 1 if dx > 0 else -1
        else:
            self.walk_phase = 0.0

    def draw(self, surface: pygame.Surface, cam_x: float, cam_y: float, glow: pygame.Surface) -> None:
        sx = int(self.x - cam_x)
        sy = int(self.y - cam_y)
        bob = math.sin(self.walk_phase) * 4.0
        surface.blit(glow, (sx - glow.get_width() // 2, sy - glow.get_height() // 2), special_flags=pygame.BLEND_RGBA_ADD)
        pygame.draw.ellipse(surface, (15, 10, 30), (sx - 18, sy + 14, 36, 12))
        pygame.draw.circle(surface, (235, 220, 255), (sx, int(sy - 4 + bob)), self.radius)
        pygame.draw.circle(surface, PALETTE["pink_glow"], (sx + self.facing * 6, int(sy - 6 + bob)), 5)


# ==============================================================================
# CONTROLES (DESKTOP + MOBILE)
# ==============================================================================
class VirtualJoystick:
    def __init__(self, center: tuple[int, int], radius: int = 64) -> None:
        self.center = center
        self.radius = radius
        self.knob = list(center)
        self.active_finger: int | None = None

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.FINGERDOWN:
            px, py = event.x * WIDTH, event.y * HEIGHT
            if math.hypot(px - self.center[0], py - self.center[1]) <= self.radius * 1.6:
                self.active_finger = event.finger_id
                self._update_knob(px, py)
        elif event.type == pygame.FINGERMOTION and event.finger_id == self.active_finger:
            self._update_knob(event.x * WIDTH, event.y * HEIGHT)
        elif event.type == pygame.FINGERUP and event.finger_id == self.active_finger:
            self.active_finger = None
            self.knob = list(self.center)

    def _update_knob(self, px: float, py: float) -> None:
        dx, dy = px - self.center[0], py - self.center[1]
        dist = math.hypot(dx, dy)
        if dist > self.radius:
            dx, dy = dx / dist * self.radius, dy / dist * self.radius
        self.knob = [self.center[0] + dx, self.center[1] + dy]

    @property
    def vector(self) -> tuple[float, float]:
        return (
            (self.knob[0] - self.center[0]) / self.radius,
            (self.knob[1] - self.center[1]) / self.radius,
        )

    def draw(self, surface: pygame.Surface) -> None:
        s = pygame.Surface((self.radius * 2 + 12, self.radius * 2 + 12), pygame.SRCALPHA)
        c = s.get_width() // 2
        pygame.draw.circle(s, (30, 20, 60, 130), (c, c), self.radius)
        pygame.draw.circle(s, (198, 162, 255, 180), (c, c), self.radius, 2)
        surface.blit(s, (self.center[0] - c, self.center[1] - c))
        pygame.draw.circle(surface, PALETTE["lilac"], (int(self.knob[0]), int(self.knob[1])), 24)


# ==============================================================================
# APLICAÇÃO PRINCIPAL
# ==============================================================================
class NossoBosqueApp:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption("NOSSO BOSQUE — UMA DECLARAÇÃO MÁGICA")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
        self.clock = pygame.time.Clock()

        self.font_title = pygame.font.SysFont("Georgia", 46, bold=True)
        self.font_lg = pygame.font.SysFont("Georgia", 28, bold=True)
        self.font_md = pygame.font.SysFont("Segoe UI", 21)
        self.font_sm = pygame.font.SysFont("Segoe UI", 16)

        self.assets = AssetManager()
        self.assets.load_all()
        self.audio = AudioController(self.assets.music_path)

        self.state = "INTRO"
        self.time = 0.0
        self.intro_alpha = 0.0
        self.intro_typewriter = Typewriter(INTRO_TEXT, cps=32.0)
        self.final_typewriter = Typewriter(FINAL_TEXT, cps=28.0)

        self.tree_pos = (WORLD_W * 0.5, WORLD_H * 0.5)
        self.clearing_pos = (WORLD_W * 0.5, 320.0)
        self.player = Player(self.tree_pos[0], self.tree_pos[1] + 290)
        self.cam_x = self.player.x - WIDTH / 2
        self.cam_y = self.player.y - HEIGHT / 2
        self.cam_offset_x = 0.0
        self.cam_offset_y = 0.0
        self.dragging_camera = False

        self.particles = ParticleSystem(200)
        self.glow_pink = make_glow_sprite(110, PALETTE["pink_glow"], 0.42)
        self.glow_blue = make_glow_sprite(110, PALETTE["blue_glow"], 0.42)
        self.glow_purple = make_glow_sprite(140, PALETTE["purple_glow"], 0.45)

        self.crystals = [
            Crystal("inicio", "CRISTAL 1 — NOSSO COMEÇO", 640, 980, PALETTE["blue_glow"]),
            Crystal("memorias", "CRISTAL 2 — NOSSAS MEMÓRIAS", 1960, 960, PALETTE["lilac"]),
            Crystal("coracao", "CRISTAL 3 — MEU CORAÇÃO", 1300, 1440, PALETTE["pink_glow"]),
        ]

        self.modal_title: str | None = None
        self.modal_text: str = ""
        self.modal_photo: PhotoItem | None = None
        self.photo_rects: list[tuple[pygame.Rect, PhotoItem]] = []

        self.mobile_controls = False
        self.joystick = VirtualJoystick((130, HEIGHT - 130))
        self.btn_enter = pygame.Rect(WIDTH // 2 - 190, HEIGHT - 150, 380, 62)
        self.btn_interact = pygame.Rect(WIDTH - 210, HEIGHT - 120, 170, 56)
        self.btn_mobile = pygame.Rect(WIDTH - 250, 18, 226, 38)

        self.btn_music_toggle = pygame.Rect(24, 18, 120, 38)
        self.slider_vol = pygame.Rect(156, 28, 140, 18)

    def run(self) -> None:
        while True:
            dt = min(0.05, self.clock.tick(FPS) / 1000.0)
            self.time += dt
            self._handle_events()
            self._update(dt)
            self._draw()
            pygame.display.flip()

    def _handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)

            self.joystick.handle_event(event)

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.modal_photo or self.modal_title:
                        self._close_modal()
                    elif self.state == "WORLD":
                        self.state = "PAUSED"
                    elif self.state == "PAUSED":
                        self.state = "WORLD"
                elif event.key == pygame.K_e and self.state == "WORLD":
                    self._interact_nearest()

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = event.pos
                if self._handle_top_bar_click(pos):
                    continue

                if self.state == "INTRO":
                    if self.btn_enter.collidepoint(pos):
                        self.state = "WORLD"
                        self.audio.play()
                elif self.state == "WORLD":
                    if self.modal_photo or self.modal_title:
                        self._close_modal()
                        continue
                    clicked_photo = next((item for r, item in self.photo_rects if r.collidepoint(pos)), None)
                    if clicked_photo:
                        self.modal_photo = clicked_photo
                        self.modal_title = clicked_photo.caption
                        continue
                    if self.mobile_controls and self.btn_interact.collidepoint(pos):
                        self._interact_nearest()
                        continue
                    self.dragging_camera = True

            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                self.dragging_camera = False

            elif event.type == pygame.MOUSEMOTION and self.dragging_camera and self.state == "WORLD":
                rel_x, rel_y = event.rel
                self.cam_offset_x = max(-240, min(240, self.cam_offset_x - rel_x * 0.7))
                self.cam_offset_y = max(-180, min(180, self.cam_offset_y - rel_y * 0.7))

    def _handle_top_bar_click(self, pos: tuple[int, int]) -> bool:
        if self.btn_music_toggle.collidepoint(pos):
            self.audio.toggle()
            return True
        if self.slider_vol.collidepoint(pos):
            ratio = (pos[0] - self.slider_vol.x) / self.slider_vol.width
            self.audio.set_volume(ratio)
            return True
        if self.btn_mobile.collidepoint(pos):
            self.mobile_controls = not self.mobile_controls
            return True
        return False

    def _close_modal(self) -> None:
        self.modal_photo = None
        self.modal_title = None
        self.modal_text = ""

    def _all_crystals_found(self) -> bool:
        return all(c.discovered for c in self.crystals)

    def _interact_nearest(self) -> None:
        px, py = self.player.x, self.player.y

        # Clareira secreta
        if self._all_crystals_found() and math.hypot(px - self.clearing_pos[0], py - self.clearing_pos[1]) < 190:
            self.final_typewriter.reset(FINAL_TEXT)
            self.state = "FINALE"
            return

        # Cristais
        for crystal in self.crystals:
            if math.hypot(px - crystal.x, py - crystal.y) < 130:
                crystal.discovered = True
                self.modal_title = crystal.title
                self.modal_photo = None
                if crystal.key == "inicio":
                    self.modal_text = "Onde tudo começou: cada conversa virou um refúgio e cada encontro, uma certeza."
                elif crystal.key == "memorias":
                    if self.assets.photos:
                        self.modal_photo = self.assets.photos[0]
                        self.modal_text = self.modal_photo.caption
                    else:
                        self.modal_text = "Adicione fotos reais em fotos/ (JPG, JPEG, PNG ou WEBP) para revelar aqui."
                else:
                    self.modal_text = "Meu coração escolhe o seu em silêncio todos os dias, Kauan."
                return

        # Árvore das lembranças
        if math.hypot(px - self.tree_pos[0], py - self.tree_pos[1]) < 240:
            self.modal_title = "ÁRVORE DAS NOSSAS LEMBRANÇAS"
            self.modal_photo = None
            if self.assets.photos:
                self.modal_text = "Aproxime-se e clique em uma das molduras luminosas ao redor dos galhos."
            else:
                self.modal_text = "Nenhuma foto encontrada em fotos/. Coloque suas imagens reais lá."

    def _update(self, dt: float) -> None:
        self.particles.update(dt, self.time)

        if self.state == "INTRO":
            self.intro_alpha = min(255.0, self.intro_alpha + dt * 95.0)
            self.intro_typewriter.update(dt)
            return

        if self.state == "FINALE":
            self.final_typewriter.update(dt)
            return

        if self.state != "WORLD" or self.modal_photo or self.modal_title:
            return

        keys = pygame.key.get_pressed()
        dx = float(keys[pygame.K_d]) - float(keys[pygame.K_a])
        dy = float(keys[pygame.K_s]) - float(keys[pygame.K_w])
        if self.mobile_controls:
            jx, jy = self.joystick.vector
            dx += jx
            dy += jy

        self.player.move(dx, dy, dt)

        # Câmera suave
        target_x = self.player.x - WIDTH / 2 + self.cam_offset_x
        target_y = self.player.y - HEIGHT / 2 + self.cam_offset_y
        self.cam_x += (target_x - self.cam_x) * min(1.0, dt * 6.5)
        self.cam_y += (target_y - self.cam_y) * min(1.0, dt * 6.5)
        self.cam_offset_x *= max(0.0, 1.0 - dt * 1.6)
        self.cam_offset_y *= max(0.0, 1.0 - dt * 1.6)

    def _draw(self) -> None:
        self.screen.fill(PALETTE["bg_dark"])
        if self.state == "INTRO":
            self._draw_intro()
        elif self.state == "FINALE":
            self._draw_finale()
        else:
            self._draw_world()
            if self.state == "PAUSED":
                self._draw_pause_overlay()
        self._draw_top_bar()

    def _draw_intro(self) -> None:
        self.particles.draw(self.screen, 0, 0, self.time)
        glow = pygame.transform.smoothscale(self.glow_purple, (780, 420))
        glow.set_alpha(int(self.intro_alpha * 0.65))
        self.screen.blit(glow, (WIDTH // 2 - 390, HEIGHT // 2 - 240), special_flags=pygame.BLEND_RGBA_ADD)

        title = self.font_title.render("NOSSO BOSQUE", True, PALETTE["lilac"])
        title.set_alpha(int(self.intro_alpha))
        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 120))

        box = pygame.Rect(WIDTH // 2 - 420, 230, 840, 210)
        draw_wrapped_text(self.screen, self.intro_typewriter.current_text, self.font_lg, PALETTE["text"], box)

        pygame.draw.rect(self.screen, (65, 28, 120), self.btn_enter, border_radius=14)
        pygame.draw.rect(self.screen, PALETTE["pink_glow"], self.btn_enter, width=2, border_radius=14)
        label = self.font_md.render("ENTRAR NA NOSSA FLORESTA", True, PALETTE["text"])
        self.screen.blit(label, label.get_rect(center=self.btn_enter.center))

    def _draw_world(self) -> None:
        self.photo_rects.clear()
        cx, cy = self.cam_x, self.cam_y

        # Cachoeira e ponte estilizadas
        wf_x = int(420 - cx)
        pygame.draw.rect(self.screen, (35, 95, 195), (wf_x, 0, 120, HEIGHT))
        pygame.draw.rect(self.screen, (110, 68, 42), (int(self.tree_pos[0] - 120 - cx), int(self.tree_pos[1] + 150 - cy), 240, 36))

        # Clareira secreta
        cl_x, cl_y = int(self.clearing_pos[0] - cx), int(self.clearing_pos[1] - cy)
        unlocked = self._all_crystals_found()
        pygame.draw.circle(self.screen, (95, 45, 150) if unlocked else (32, 24, 52), (cl_x, cl_y), 140)
        pygame.draw.circle(self.screen, PALETTE["pink_glow"] if unlocked else PALETTE["muted"], (cl_x, cl_y), 140, 2)

        # Cristais
        for crystal in self.crystals:
            sx, sy = int(crystal.x - cx), int(crystal.y - cy)
            pulse = 6 * math.sin(self.time * 3.0 + crystal.x)
            pts = [(sx, sy - 34 - pulse), (sx + 20, sy), (sx, sy + 34 + pulse), (sx - 20, sy)]
            self.screen.blit(self.glow_blue if crystal.key == "inicio" else self.glow_pink, (sx - 110, sy - 110), special_flags=pygame.BLEND_RGBA_ADD)
            pygame.draw.polygon(self.screen, crystal.color, pts)
            tag = self.font_sm.render(crystal.title, True, PALETTE["text"])
            self.screen.blit(tag, (sx - tag.get_width() // 2, sy + 44))

        # Árvore das lembranças
        tx, ty = int(self.tree_pos[0] - cx), int(self.tree_pos[1] - cy)
        self.screen.blit(self.glow_purple, (tx - 140, ty - 140), special_flags=pygame.BLEND_RGBA_ADD)
        pygame.draw.rect(self.screen, (68, 38, 56), (tx - 44, ty - 40, 88, 170), border_radius=12)
        pygame.draw.circle(self.screen, (98, 42, 148), (tx, ty - 95), 115)
        pygame.draw.circle(self.screen, (162, 68, 176), (tx - 68, ty - 55), 76)
        pygame.draw.circle(self.screen, (74, 118, 210), (tx + 72, ty - 52), 78)

        # Molduras luminosas ao se aproximar
        dist_tree = math.hypot(self.player.x - self.tree_pos[0], self.player.y - self.tree_pos[1])
        if dist_tree < 360 and self.assets.photos:
            count = len(self.assets.photos)
            for i, photo in enumerate(self.assets.photos):
                angle = self.time * 0.35 + (math.tau * i / count)
                mx = tx + int(math.cos(angle) * 215)
                my = ty - 40 + int(math.sin(angle) * 135)
                rect = pygame.Rect(mx - 56, my - 56, 112, 112)
                pygame.draw.rect(self.screen, PALETTE["pink_glow"], rect.inflate(10, 10), width=2, border_radius=10)
                scaled = self.assets._scale_fit(photo.surface, 104, 104)
                self.screen.blit(scaled, scaled.get_rect(center=rect.center))
                self.photo_rects.append((rect, photo))

        self.particles.draw(self.screen, cx, cy, self.time)
        self.player.draw(self.screen, cx, cy, self.glow_pink)

        found = sum(1 for c in self.crystals if c.discovered)
        hud = self.font_sm.render(
            f"Cristais: {found}/3  |  WASD: mover  |  Mouse: câmera  |  E: interagir  |  ESC: pausar",
            True,
            PALETTE["text"],
        )
        self.screen.blit(hud, (24, HEIGHT - 38))

        if self.mobile_controls:
            self.joystick.draw(self.screen)
            pygame.draw.rect(self.screen, (130, 45, 175), self.btn_interact, border_radius=12)
            txt = self.font_sm.render("INTERAGIR (E)", True, PALETTE["text"])
            self.screen.blit(txt, txt.get_rect(center=self.btn_interact.center))

        if self.modal_title:
            self._draw_modal()

    def _draw_modal(self) -> None:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((6, 4, 14, 195))
        self.screen.blit(overlay, (0, 0))

        box = pygame.Rect(WIDTH // 2 - 420, HEIGHT // 2 - 240, 840, 480)
        pygame.draw.rect(self.screen, (24, 15, 48), box, border_radius=18)
        pygame.draw.rect(self.screen, PALETTE["pink_glow"], box, width=2, border_radius=18)

        title = self.font_lg.render(self.modal_title or "", True, PALETTE["lilac"])
        self.screen.blit(title, (box.centerx - title.get_width() // 2, box.y + 24))

        if self.modal_photo:
            img = self.assets._scale_fit(self.modal_photo.surface, 520, 290)
            self.screen.blit(img, img.get_rect(center=(box.centerx, box.y + 225)))
            cap = self.font_md.render(self.modal_photo.caption, True, PALETTE["text"])
            self.screen.blit(cap, (box.centerx - cap.get_width() // 2, box.bottom - 76))
        else:
            draw_wrapped_text(self.screen, self.modal_text, self.font_md, PALETTE["text"], box.inflate(-80, -120))

        hint = self.font_sm.render("Clique ou pressione ESC para fechar", True, PALETTE["muted"])
        self.screen.blit(hint, (box.centerx - hint.get_width() // 2, box.bottom - 34))

    def _draw_finale(self) -> None:
        self.particles.draw(self.screen, 0, 0, self.time)
        pulse = 1.0 + 0.08 * math.sin(self.time * 4.0)
        cx, cy = WIDTH // 2, 220
        self.screen.blit(pygame.transform.smoothscale(self.glow_pink, (int(340 * pulse), int(340 * pulse))), (cx - int(170 * pulse), cy - int(170 * pulse)), special_flags=pygame.BLEND_RGBA_ADD)

        # Coração paramétrico
        pts = []
        for i in range(120):
            t = math.tau * i / 120
            hx = 16 * (math.sin(t) ** 3)
            hy = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
            pts.append((cx + hx * 6.2 * pulse, cy + hy * 6.2 * pulse))
        pygame.draw.polygon(self.screen, PALETTE["pink_glow"], pts)

        names = self.font_title.render("KAUANY ♡ KAUAN", True, PALETTE["text"])
        self.screen.blit(names, (WIDTH // 2 - names.get_width() // 2, 340))

        box = pygame.Rect(WIDTH // 2 - 440, 415, 880, 220)
        draw_wrapped_text(self.screen, self.final_typewriter.current_text, self.font_md, PALETTE["lilac"], box)

    def _draw_pause_overlay(self) -> None:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((8, 6, 18, 175))
        self.screen.blit(overlay, (0, 0))
        txt = self.font_title.render("PAUSADO — ESC PARA CONTINUAR", True, PALETTE["text"])
        self.screen.blit(txt, txt.get_rect(center=(WIDTH // 2, HEIGHT // 2)))

    def _draw_top_bar(self) -> None:
        pygame.draw.rect(self.screen, (52, 28, 96), self.btn_music_toggle, border_radius=8)
        lbl = "Pausar" if self.audio.playing else "Tocar"
        t = self.font_sm.render(lbl, True, PALETTE["text"])
        self.screen.blit(t, t.get_rect(center=self.btn_music_toggle.center))

        pygame.draw.rect(self.screen, (40, 32, 68), self.slider_vol, border_radius=8)
        fill_w = int(self.slider_vol.width * self.audio.volume)
        pygame.draw.rect(self.screen, PALETTE["pink_glow"], (self.slider_vol.x, self.slider_vol.y, fill_w, self.slider_vol.height), border_radius=8)

        pygame.draw.rect(self.screen, (42, 30, 72), self.btn_mobile, border_radius=8)
        m_lbl = "Controles Mobile: ON" if self.mobile_controls else "Controles Mobile: OFF"
        mt = self.font_sm.render(m_lbl, True, PALETTE["text"])
        self.screen.blit(mt, mt.get_rect(center=self.btn_mobile.center))


if __name__ == "__main__":
    NossoBosqueApp().run()
