import pygame
import random
import sys

WIDTH, HEIGHT = 800, 600
FPS = 60

PLAYER_SPEED = 6
BULLET_SPEED = 10
ENEMY_X_SPEED = 1.0
ENEMY_DROP = 20
ENEMY_BULLET_PROB = 0.002

ROWS = 4
COLUMNS = 9
ENEMY_X_SPACING = 60
ENEMY_Y_SPACING = 50
ENEMY_OFFSET_X = 80
ENEMY_OFFSET_Y = 60

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (100, 255, 100)
RED = (255, 90, 90)
YELLOW = (255, 230, 80)
BLUE = (80, 160, 255)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Space Invaders - Simple")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 30)
big_font = pygame.font.SysFont(None, 64)

class Player:
    def __init__(self):
        self.width = 50
        self.height = 20
        self.x = WIDTH // 2
        self.y = HEIGHT - 60
        self.rect = pygame.Rect(0,0,self.width,self.height)
        self.cooldown = 0
        self.lives = 3

    def update(self, keys):
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.x -= PLAYER_SPEED
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.x += PLAYER_SPEED
        self.x = max(self.width//2, min(WIDTH - self.width//2, self.x))
        self.rect.center = (self.x, self.y)
        if self.cooldown > 0:
            self.cooldown -= 1

    def draw(self, surf):
        cx, cy = self.rect.center
        points = [(cx, cy-12), (cx-25, cy+12), (cx+25, cy+12)]
        pygame.draw.polygon(surf, BLUE, points)
        # draw lives
        for i in range(self.lives):
            pygame.draw.rect(surf, RED, (10 + i*22, HEIGHT-30, 16, 12))

    def shoot(self):
        if self.cooldown == 0:
            self.cooldown = 12 
            return Bullet(self.x, self.y-18, -BULLET_SPEED, 'player')
        return None

class Bullet:
    def __init__(self, x, y, vy, owner):
        self.x = x
        self.y = y
        self.vy = vy
        self.r = 4
        self.owner = owner 
        self.rect = pygame.Rect(self.x-self.r, self.y-self.r, self.r*2, self.r*2)

    def update(self):
        self.y += self.vy
        self.rect.center = (self.x, self.y)

    def draw(self, surf):
        color = YELLOW if self.owner=='player' else RED
        pygame.draw.circle(surf, color, (int(self.x), int(self.y)), self.r)

    def off_screen(self):
        return self.y < -10 or self.y > HEIGHT + 10

class Enemy:
    def __init__(self, x, y, row, col):
        self.x = x
        self.y = y
        self.width = 36
        self.height = 24
        self.rect = pygame.Rect(self.x-self.width//2, self.y-self.height//2, self.width, self.height)
        self.alive = True
        self.row = row
        self.col = col

    def update_rect(self):
        self.rect.topleft = (self.x - self.width//2, self.y - self.height//2)

    def draw(self, surf):
        if not self.alive:
            return
        pygame.draw.rect(surf, GREEN, self.rect)
        eye_y = self.y - 4
        pygame.draw.circle(surf, BLACK, (self.x-8, eye_y), 3)
        pygame.draw.circle(surf, BLACK, (self.x+8, eye_y), 3)

def make_enemies():
    enemies = []
    for r in range(ROWS):
        for c in range(COLUMNS):
            x = ENEMY_OFFSET_X + c * ENEMY_X_SPACING
            y = ENEMY_OFFSET_Y + r * ENEMY_Y_SPACING
            enemies.append(Enemy(x, y, r, c))
    return enemies

player = Player()
bullets = []
enemies = make_enemies()
enemy_speed = ENEMY_X_SPEED
enemy_direction = 1 
score = 0
game_over = False
win = False
frame_count = 0

def draw_text_center(surf, text, y, font_, color=WHITE):
    txt = font_.render(text, True, color)
    surf.blit(txt, (WIDTH//2 - txt.get_width()//2, y))

while True:
    clock.tick(FPS)
    keys = pygame.key.get_pressed()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and not game_over:
                b = player.shoot()
                if b:
                    bullets.append(b)
            if event.key == pygame.K_r and (game_over or win):
                # reset
                player = Player()
                bullets = []
                enemies = make_enemies()
                enemy_speed = ENEMY_X_SPEED
                enemy_direction = 1
                score = 0
                game_over = False
                win = False
                frame_count = 0

    if not game_over and not win:
        frame_count += 1
        player.update(keys)

        hit_edge = False
        for e in enemies:
            if not e.alive:
                continue
            e.x += enemy_direction * enemy_speed
            e.update_rect()
            if e.x - e.width//2 <= 0 or e.x + e.width//2 >= WIDTH:
                hit_edge = True
        if hit_edge:
            enemy_direction *= -1
            for e in enemies:
                if e.alive:
                    e.y += ENEMY_DROP
                    e.update_rect()

        if frame_count % (FPS * 10) == 0:
            enemy_speed += 0.05

        for e in enemies:
            if e.alive and random.random() < ENEMY_BULLET_PROB:
                bullets.append(Bullet(e.x, e.y+18, BULLET_SPEED/1.2, 'enemy'))


        for b in bullets[:]:
            b.update()
            if b.off_screen():
                bullets.remove(b)
                continue
            if b.owner == 'player':
                for e in enemies:
                    if e.alive and e.rect.collidepoint(b.x, b.y):
                        e.alive = False
                        bullets.remove(b)
                        score += 10
                        break
            else:
                if player.rect.collidepoint(b.x, b.y):
                    bullets.remove(b)
                    player.lives -= 1
                    if player.lives <= 0:
                        game_over = True
        for e in enemies:
            if e.alive and e.y + e.height//2 >= player.y - 20:
                game_over = True
                break

        if not any(e.alive for e in enemies):
            win = True

    screen.fill(BLACK)
    score_surf = font.render(f"Score: {score}", True, WHITE)
    screen.blit(score_surf, (10, 10))
    inst = font.render("Move: ← →  or A/D   Shoot: SPACE   Restart: R", True, WHITE)
    screen.blit(inst, (WIDTH//2 - inst.get_width()//2, 10))

    player.draw(screen)

    for e in enemies:
        e.draw(screen)

    for b in bullets:
        b.draw(screen)

    if game_over:
        draw_text_center(screen, "GAME OVER - Press R to Restart", HEIGHT//2 - 20, big_font, RED)
    if win:
        draw_text_center(screen, "YOU WIN! - Press R to Play Again", HEIGHT//2 - 20, big_font, GREEN)

    pygame.display.flip()

