import pygame
import random
import math
import sys

pygame.init()

# Dimensions de la fenêtre
WIDTH, HEIGHT = 950, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Cozy Music Box & Falling Stars Simulator")
clock = pygame.time.Clock()

# Couleurs (Thème Nuit Douce, Pastel & Poétique)
BG_COLOR = (15, 18, 34)
BOX_WOOD = (92, 64, 86)
BOX_TOP = (242, 224, 248)
BOX_ACCENT = (255, 165, 205)
GOLD_STAR = (255, 224, 120)
PINK_STAR = (255, 165, 210)
BLUE_STAR = (155, 215, 255)
TEXT_COLOR = (245, 246, 255)
GRAY = (132, 140, 168)

# Polices
font_medium = pygame.font.SysFont("Arial", 20, bold=True)
font_small = pygame.font.SysFont("Arial", 14)

class FallingStar:
    def __init__(self, x=None, y=None, burst=False):
        self.x = float(x if x is not None else random.uniform(40, WIDTH - 40))
        self.y = float(y if y is not None else random.uniform(80, HEIGHT - 160))
        self.vx = random.uniform(-1.4, 1.4) if burst else random.uniform(-0.35, 0.35)
        self.vy = random.uniform(-2.2, 1.4) if burst else random.uniform(0.7, 1.6)
        self.color = random.choice([GOLD_STAR, PINK_STAR, BLUE_STAR])
        self.size = random.randint(4, 7) if burst else random.randint(3, 5)
        self.twinkle = random.uniform(0, math.pi * 2)
        self.life = 170 if burst else 260
        self.max_life = self.life

    def update(self, mouse_pos):
        self.twinkle += 0.08
        self.vy += 0.015

        if mouse_pos[1] > 80:
            dx = self.x - mouse_pos[0]
            dy = self.y - mouse_pos[1]
            dist = math.hypot(dx, dy)
            if 0 < dist < 90:
                push = (90 - dist) / 90 * 0.14
                self.vx += (dx / dist) * push
                self.vy += (dy / dist) * push * 0.5

        self.x += self.vx
        self.y += self.vy
        self.vx *= 0.985
        self.life -= 1

    def draw(self, surface):
        if self.life <= 0:
            return
        alpha = max(0, min(240, int((self.life / self.max_life) * 240)))
        pulse = 0.75 + 0.25 * math.sin(self.twinkle)
        r = max(2, int(self.size * pulse))

        surf = pygame.Surface((r * 4 + 4, r * 4 + 4), pygame.SRCALPHA)
        cx, cy = r * 2 + 2, r * 2 + 2
        col = (*self.color, alpha)

        # Petite étoile à 4 branches + centre doux
        pygame.draw.line(surf, col, (cx - r * 2, cy), (cx + r * 2, cy), 2)
        pygame.draw.line(surf, col, (cx, cy - r * 2), (cx, cy + r * 2), 2)
        pygame.draw.circle(surf, col, (cx, cy), r)

        surface.blit(surf, (int(self.x) - cx, int(self.y) - cy))

# Initialisation
box_cx = WIDTH // 2
box_cy = HEIGHT - 125
drum_angle = 0.0
wind_boost = 0.0

stars = [FallingStar() for _ in range(28)]
mini_moons = [(150, 145), (WIDTH - 165, 165)]

running = True
while running:
    mouse_pos = pygame.mouse.get_pos()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and mouse_pos[1] > 80:
                for _ in range(9):
                    stars.append(FallingStar(mouse_pos[0], mouse_pos[1], burst=True))
                wind_boost = 0.06

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_w:
                wind_boost = 0.08
                for _ in range(6):
                    stars.append(FallingStar(box_cx + random.randint(-70, 70), box_cy - 35, burst=True))
            elif event.key == pygame.K_m:
                if len(mini_moons) < 6:
                    mini_moons.append((random.randint(90, WIDTH - 90), random.randint(95, HEIGHT - 230)))
            elif event.key == pygame.K_r:
                stars = [FallingStar() for _ in range(24)]
                mini_moons = [(150, 145), (WIDTH - 165, 165)]
                wind_boost = 0.0

    # Maintenir un flux doux d'étoiles
    if len(stars) < 35 and random.random() < 0.14:
        stars.append(FallingStar(y=80))

    for st in stars[:]:
        st.update(mouse_pos)
        if st.life <= 0 or st.y > HEIGHT - 50:
            stars.remove(st)

    # Rotation douce du cylindre de la boîte à musique
    drum_angle += 0.025 + wind_boost
    wind_boost = max(0.0, wind_boost - 0.001)

    # --- RENDU GRAPHIQUE ---
    screen.fill(BG_COLOR)

    # Petites lunes douces dans le ciel
    for mx, my in mini_moons:
        pygame.draw.circle(screen, (250, 238, 195), (mx, my), 14)
        pygame.draw.circle(screen, BG_COLOR, (mx + 6, my - 3), 12)

    # Étoiles scintillantes et tombantes
    for st in stars:
        st.draw(screen)

    # Boîte à musique cosy en bas au centre
    base_rect = pygame.Rect(box_cx - 125, box_cy, 250, 72)
    pygame.draw.rect(screen, BOX_WOOD, base_rect, border_radius=14)
    pygame.draw.rect(screen, BOX_ACCENT, base_rect, 2, border_radius=14)

    top_rect = pygame.Rect(box_cx - 112, box_cy - 26, 224, 30)
    pygame.draw.rect(screen, BOX_TOP, top_rect, border_radius=10)

    # Cylindre musical rotatif avec petites notes/picots
    drum_rect = pygame.Rect(box_cx - 72, box_cy - 44, 144, 24)
    pygame.draw.rect(screen, (195, 175, 220), drum_rect, border_radius=10)
    for i in range(7):
        px = box_cx - 56 + i * 18
        py = box_cy - 32 + int(math.sin(drum_angle + i * 0.9) * 6)
        pygame.draw.circle(screen, GOLD_STAR, (px, py), 3)

    # Petite manivelle sur le côté droit
    knob_x = box_cx + 136
    knob_y = box_cy + 36 + int(math.sin(drum_angle * 2) * 8)
    pygame.draw.line(screen, BOX_ACCENT, (box_cx + 125, box_cy + 36), (knob_x, knob_y), 3)
    pygame.draw.circle(screen, GOLD_STAR, (knob_x, knob_y), 6)

    # --- HUD ET INSTRUCTIONS ---
    title_txt = font_medium.render("COZY MUSIC BOX — MÉLODIE D'ÉTOILES & DOUCEUR", True, TEXT_COLOR)
    screen.blit(title_txt, (WIDTH // 2 - title_txt.get_width() // 2, 12))

    stats_txt = font_small.render(f"Étoiles : {len(stars)} | Lunes : {len(mini_moons)}", True, GOLD_STAR)
    screen.blit(stats_txt, (40, 42))

    inst_txt = font_small.render("CLIC GAUCHE : Pluie d'étoiles | W : Remonter la boîte | M : Lune | R : Reset", True, GRAY)
    screen.blit(inst_txt, (WIDTH - inst_txt.get_width() - 40, 42))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()