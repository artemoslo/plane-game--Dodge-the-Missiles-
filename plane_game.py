import pygame
import math
import random
import os
 
# --- Setup ---
pygame.init()
WIDTH, HEIGHT = 1600, 1100
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Dodge the Missiles!")
clock = pygame.time.Clock()
font      = pygame.font.SysFont(None, 36)
font_big  = pygame.font.SysFont(None, 56)
font_hint = pygame.font.SysFont(None, 32)
 
# --- Colors ---
WHITE  = (255, 255, 255)
BLACK  = (0,   0,   0)
GRAY   = (160, 160, 160)
RED    = (220, 50,  50)
YELLOW = (255, 220, 0)
ORANGE = (255, 140, 0)

# --- Load plane sprite ---
# The image file must be in the same folder as this script
script_dir  = os.path.dirname(os.path.abspath(__file__))
plane_image_orig = pygame.image.load(os.path.join(script_dir, "plane_for_game.png")).convert()
plane_image_orig.set_colorkey(BLACK)          # black background becomes transparent
PLANE_SIZE = 80                               # display size in pixels
plane_image_orig = pygame.transform.scale(plane_image_orig, (PLANE_SIZE, PLANE_SIZE))
 
# --- Plane state ---
def reset():
    return {
        "x": WIDTH / 2,
        "y": HEIGHT / 2,
        "angle": 0,          # 0 = nose pointing up
        "speed": 3,
        "turn": 3,
    }
 
plane = reset()
missiles   = []
spawn_timer = 0
spawn_delay = 90   # frames between spawns (shrinks over time)
score = 0
game_over = False
 
# --- Draw plane using the loaded sprite ---
# pygame.transform.rotate rotates counter-clockwise, our angle is clockwise → use -angle
def draw_plane(surface, x, y, angle):
    rotated = pygame.transform.rotate(plane_image_orig, -angle)
    rect    = rotated.get_rect(center=(int(x), int(y)))
    surface.blit(rotated, rect)
 
# --- Helper: rotate a local point around center (same system as plane) ---
def rot_pt(cx, cy, fwd, right, angle):
    r = math.radians(angle)
    return (cx + right * math.cos(r) + fwd * math.sin(r),
            cy + right * math.sin(r) - fwd * math.cos(r))

# --- Draw missile (sleek military design: white body, red tip, dark fins) ---
def draw_missile(surface, mx, my, angle):
    def p(fwd, right):
        return rot_pt(mx, my, fwd, right, angle)

    # Main body — light silver/white, very visible on dark sky
    body = [p(9, 3), p(9, -3), p(-7, -3), p(-7, 3)]
    pygame.draw.polygon(surface, (220, 225, 235), body)

    # Red warhead tip
    tip = [p(9, 3), p(9, -3), p(14, 0)]
    pygame.draw.polygon(surface, (210, 40, 40), tip)

    # Dark stripe in the middle of body
    stripe = [p(3, 3), p(3, -3), p(-1, -3), p(-1, 3)]
    pygame.draw.polygon(surface, (60, 65, 80), stripe)

    # Tail cone — narrowing end
    cone = [p(-7, 3), p(-7, -3), p(-11, 0)]
    pygame.draw.polygon(surface, (170, 175, 185), cone)

    # Delta fins — dark, swept back
    left_fin  = [p(-4,-3), p(-9,-3), p(-11,-9)]
    right_fin = [p(-4, 3), p(-9, 3), p(-11, 9)]
    pygame.draw.polygon(surface, (50, 55, 70), left_fin)
    pygame.draw.polygon(surface, (50, 55, 70), right_fin)
    pygame.draw.polygon(surface, (30, 35, 50), left_fin,  1)
    pygame.draw.polygon(surface, (30, 35, 50), right_fin, 1)

    # Crisp outline
    pygame.draw.polygon(surface, (100, 105, 120), body, 1)

# --- Spawn missile from a random screen edge ---
# Stores [x, y, angle] — angle updated each frame to face the plane
def spawn_missile():
    side = random.choice(["top", "bottom", "left", "right"])
    if side == "top":
        return [float(random.randint(0, WIDTH)), 0.0, 0.0]
    elif side == "bottom":
        return [float(random.randint(0, WIDTH)), float(HEIGHT), 0.0]
    elif side == "left":
        return [0.0, float(random.randint(0, HEIGHT)), 0.0]
    else:
        return [float(WIDTH), float(random.randint(0, HEIGHT)), 0.0]
 
# --- Draw a key cap button ---
def draw_key(surface, label, x, y, w=38, h=38):
    rect = pygame.Rect(x, y, w, h)
    pygame.draw.rect(surface, (60, 60, 60), rect, border_radius=6)
    pygame.draw.rect(surface, GRAY, rect, 2, border_radius=6)
    txt = font_hint.render(label, True, WHITE)
    surface.blit(txt, (x + w//2 - txt.get_width()//2,
                        y + h//2 - txt.get_height()//2))

# --- Draw arrow key ---
def draw_arrow_key(surface, direction, x, y, w=38, h=38):
    rect = pygame.Rect(x, y, w, h)
    pygame.draw.rect(surface, (60, 60, 60), rect, border_radius=6)
    pygame.draw.rect(surface, GRAY, rect, 2, border_radius=6)
    
    cx, cy = x + w//2, y + h//2
    
    if direction == "left":
        # Draw left arrow
        pygame.draw.line(surface, WHITE, (cx + 7, cy - 7), (cx - 6, cy), 2)
        pygame.draw.line(surface, WHITE, (cx + 7, cy + 7), (cx - 6, cy), 2)
    elif direction == "right":
        # Draw right arrow
        pygame.draw.line(surface, WHITE, (cx - 7, cy - 7), (cx + 6, cy), 2)
        pygame.draw.line(surface, WHITE, (cx - 7, cy + 7), (cx + 6, cy), 2)
 
# --- Draw controls hint at the bottom ---
def draw_hint(surface):
    base_y = HEIGHT - 52
    cx = WIDTH // 2
 
    # "A" key
    draw_key(surface, "A",    cx - 110, base_y)
    # left arrow
    draw_arrow_key(surface, "left",  cx - 65,  base_y)
 
    # separator
    sep = font_hint.render("turn", True, GRAY)
    surface.blit(sep, (cx - sep.get_width()//2, base_y + 10))
 
    # right arrow
    draw_arrow_key(surface, "right", cx + 27,  base_y)
    # "D" key
    draw_key(surface, "D",    cx + 72,  base_y)
 
# --- Night sky background: generate stars and clouds once ---
random.seed(42)  # fixed seed so the background is always the same

# Stars: list of (x, y, radius, brightness)
stars = [
    (random.randint(0, WIDTH), random.randint(0, HEIGHT),
     random.choice([1, 1, 1, 2]),
     random.randint(140, 255))
    for _ in range(280)
]

# Clouds: list of (x, y, width, height, alpha) — dark blueish blobs
clouds = [
    (random.randint(0, WIDTH), random.randint(0, HEIGHT),
     random.randint(120, 260), random.randint(40, 80),
     random.randint(18, 38))
    for _ in range(10)
]
random.seed()  # restore random seed to normal for gameplay

# Pre-draw the background onto a surface so we don't rebuild it every frame
background = pygame.Surface((WIDTH, HEIGHT))
background.fill((18, 28, 65))         # dark navy, slightly lighter

# Draw subtle cloud blobs onto background
for (cx, cy, cw, ch, ca) in clouds:
    cloud_surf = pygame.Surface((cw, ch), pygame.SRCALPHA)
    pygame.draw.ellipse(cloud_surf, (30, 45, 80, ca), (0, 0, cw, ch))
    background.blit(cloud_surf, (cx - cw//2, cy - ch//2))

# Draw stars onto background
for (sx, sy, sr, sb) in stars:
    col = (sb, sb, min(sb + 30, 255))  # slightly blue-white
    pygame.draw.circle(background, col, (sx, sy), sr)

# --- Game loop ---
running = True
 
while running:
    clock.tick(60)
 
    # ---- Events ----
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if game_over and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                plane      = reset()
                missiles   = []
                score      = 0
                spawn_timer = 0
                spawn_delay = 90
                game_over  = False
 
    if not game_over:
 
        # ---- Input: A / left-arrow = turn left,  D / right-arrow = turn right ----
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]  or keys[pygame.K_a]:
            plane["angle"] -= plane["turn"]
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            plane["angle"] += plane["turn"]
 
        # ---- Move plane forward ----
        rad = math.radians(plane["angle"])
        plane["x"] += math.sin(rad) * plane["speed"]
        plane["y"] -= math.cos(rad) * plane["speed"]
 
        # ---- Wrap around edges ----
        plane["x"] %= WIDTH
        plane["y"] %= HEIGHT
 
        # ---- Spawn missiles ----
        spawn_timer += 1
        if spawn_timer >= spawn_delay:
            missiles.append(spawn_missile())
            spawn_timer = 0
            spawn_delay = max(28, spawn_delay - 2)
 
        # ---- Move missiles toward plane ----
        missile_speed = 2.0
        for m in missiles:
            dx = plane["x"] - m[0]
            dy = plane["y"] - m[1]
            dist = math.hypot(dx, dy)
            if dist != 0:
                m[0] += (dx / dist) * missile_speed
                m[1] += (dy / dist) * missile_speed
                # Update missile angle so nose always faces the plane
                m[2] = math.degrees(math.atan2(dx, -dy))
 
        # ---- Collision ----
        for m in missiles:
            if math.hypot(plane["x"] - m[0], plane["y"] - m[1]) < 16:
                game_over = True
 
        score += 1
 
    # ---- Draw ----
    # Night sky background (pre-drawn surface with stars and clouds)
    screen.blit(background, (0, 0))
 
    for m in missiles:
        draw_missile(screen, m[0], m[1], m[2])
 
    draw_plane(screen, plane["x"], plane["y"], plane["angle"])
 
    # Score
    score_text = font.render(f"Score: {score // 60}s", True, WHITE)
    screen.blit(score_text, (10, 10))
 
    # Controls hint (always visible)
    if not game_over:
        draw_hint(screen)
 
    # Game-over overlay
    if game_over:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 140))
        screen.blit(overlay, (0, 0))
 
        msg1 = font_big.render("GAME OVER!", True, RED)
        msg2 = font.render(f"You survived {score // 60} seconds", True, WHITE)
        msg3 = font.render("Press  R  to restart", True, GRAY)
        screen.blit(msg1, (WIDTH//2 - msg1.get_width()//2, HEIGHT//2 - 70))
        screen.blit(msg2, (WIDTH//2 - msg2.get_width()//2, HEIGHT//2 - 10))
        screen.blit(msg3, (WIDTH//2 - msg3.get_width()//2, HEIGHT//2 + 35))
 
    pygame.display.flip()
 
pygame.quit()