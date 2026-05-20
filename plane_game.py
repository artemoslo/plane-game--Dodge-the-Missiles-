import pygame
import math
import random
 
# --- Setup ---
pygame.init()
WIDTH, HEIGHT = 1200, 900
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
 
# --- Draw plane as a triangle pointing in its travel direction ---
def draw_plane(surface, x, y, angle):
    rad = math.radians(angle)
    nose  = ( math.sin(rad) * 22, -math.cos(rad) * 22)
    left  = (-math.cos(rad) * 11, -math.sin(rad) * 11)
    right = ( math.cos(rad) * 11,  math.sin(rad) * 11)
    pts = [
        (x + nose[0],  y + nose[1]),
        (x + left[0],  y + left[1]),
        (x + right[0], y + right[1]),
    ]
    pygame.draw.polygon(surface, YELLOW, pts)
    pygame.draw.polygon(surface, ORANGE, pts, 2)
 
# --- Draw missile ---
def draw_missile(surface, mx, my):
    pygame.draw.circle(surface, RED,    (int(mx), int(my)), 8)
    pygame.draw.circle(surface, ORANGE, (int(mx), int(my)), 8, 2)
 
# --- Spawn missile from a random screen edge ---
def spawn_missile():
    side = random.choice(["top", "bottom", "left", "right"])
    if side == "top":
        return [float(random.randint(0, WIDTH)), 0.0]
    elif side == "bottom":
        return [float(random.randint(0, WIDTH)), float(HEIGHT)]
    elif side == "left":
        return [0.0, float(random.randint(0, HEIGHT))]
    else:
        return [float(WIDTH), float(random.randint(0, HEIGHT))]
 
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
 
        # ---- Collision ----
        for m in missiles:
            if math.hypot(plane["x"] - m[0], plane["y"] - m[1]) < 16:
                game_over = True
 
        score += 1
 
    # ---- Draw ----
    screen.fill(BLACK)
 
    # Grid
    for gx in range(0, WIDTH, 50):
        pygame.draw.line(screen, (20, 20, 20), (gx, 0), (gx, HEIGHT))
    for gy in range(0, HEIGHT, 50):
        pygame.draw.line(screen, (20, 20, 20), (0, gy), (WIDTH, gy))
 
    for m in missiles:
        draw_missile(screen, m[0], m[1])
 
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