import pygame
import random
import math

pygame.init()

# ==========================
# НАСТРОЙКИ
# ==========================

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

scores = 0
MAX_LIVES = 3

SKY = (135, 206, 250)


# ==========================
# ОБЛАКА
# ==========================

class Cloud(pygame.sprite.Sprite):

    def __init__(self):
        super().__init__()

        self.surf = pygame.image.load(
            "cloud.png"
        ).convert()

        self.surf.set_colorkey((0, 0, 0))

        self.rect = self.surf.get_rect(
            center=(
                random.randint(820, 900),
                random.randint(0, SCREEN_HEIGHT)
            )
        )

    def update(self):
        self.rect.x -= 3

        if self.rect.right < 0:
            self.kill()


# ==========================
# РАКЕТЫ
# ==========================

class Enemy(pygame.sprite.Sprite):

    def __init__(self):
        super().__init__()

        self.surf = pygame.image.load(
            "missile.png"
        ).convert_alpha()

        self.rect = self.surf.get_rect(
            center=(
                random.randint(820, 900),
                random.randint(40, 560)
            )
        )

        self.speed = random.randint(2, 4)

    def update(self):

        self.rect.x -= self.speed

        if self.rect.right < 0:
            self.kill()


# ==========================
# ДРОПЫ С НЕБА (СЕРДЦЕ И БРОНЯ)
# ==========================

class Drop(pygame.sprite.Sprite):

    def __init__(self, kind=None):
        super().__init__()

        self.kind = kind if kind else random.choice(["heart", "armor"])

        self.surf = pygame.Surface(
            (32, 32),
            pygame.SRCALPHA
        )

        if self.kind == "heart":
            pygame.draw.circle(self.surf, (220, 20, 60), (11, 12), 7)
            pygame.draw.circle(self.surf, (220, 20, 60), (21, 12), 7)
            pygame.draw.polygon(self.surf, (220, 20, 60), [(4, 15), (28, 15), (16, 29)])
        else:
            pygame.draw.polygon(
                self.surf,
                (30, 144, 255),
                [(16, 3), (28, 8), (25, 21), (16, 29), (7, 21), (4, 8)]
            )
            pygame.draw.polygon(
                self.surf,
                (135, 206, 250),
                [(16, 3), (28, 8), (25, 21), (16, 29), (7, 21), (4, 8)],
                2
            )

        self.rect = self.surf.get_rect(
            center=(
                random.randint(120, SCREEN_WIDTH - 60),
                -20
            )
        )

        self.speed_y = random.randint(2, 3)
        self.speed_x = random.choice([-1, 0, 1])

    def update(self):
        self.rect.y += self.speed_y
        self.rect.x += self.speed_x

        if self.rect.top > SCREEN_HEIGHT:
            self.kill()


# ==========================
# ПУЛИ
# ==========================

class Bullet(pygame.sprite.Sprite):

    def __init__(self, pos):
        super().__init__()

        self.surf = pygame.Surface(
            (30, 12),
            pygame.SRCALPHA
        )

        pygame.draw.ellipse(
            self.surf,
            (255, 255, 0),
            (0, 0, 30, 12)
        )

        self.rect = self.surf.get_rect(
            center=pos
        )

        self.speed = 12
        self.old_rect = self.rect.copy()

    def update(self):

        self.old_rect = self.rect.copy()

        self.rect.x += self.speed

        if self.rect.left > SCREEN_WIDTH:
            self.kill()


# ==========================
# САМОЛЁТ
# ==========================

class Player(pygame.sprite.Sprite):

    def __init__(self):
        super().__init__()

        self.surf = pygame.image.load(
            "jet.png"
        ).convert_alpha()

        self.rect = self.surf.get_rect(
            center=(100, SCREEN_HEIGHT // 2)
        )

        self.speed = 7

    def update(self, keys):

        if keys[pygame.K_UP]:
            self.rect.y -= self.speed

        if keys[pygame.K_DOWN]:
            self.rect.y += self.speed

        if keys[pygame.K_LEFT]:
            self.rect.x -= self.speed

        if keys[pygame.K_RIGHT]:
            self.rect.x += self.speed

        self.rect.clamp_ip(
            pygame.Rect(
                0, 0,
                SCREEN_WIDTH,
                SCREEN_HEIGHT
            )
        )


# ==========================
# РЕТРО-ВЗРЫВ
# ==========================

class Explosion:

    def __init__(self, pos, big=False):

        self.x, self.y = pos

        self.start_time = pygame.time.get_ticks()

        self.duration = 1300 if big else 800

        self.big = big

        self.particles = []

        count = 85 if big else 40

        for i in range(count):

            angle = random.uniform(
                0, math.pi * 2
            )

            speed = random.uniform(
                2, 9 if big else 6
            )

            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed

            color = random.choice([
                (255, 255, 255),
                (255, 255, 0),
                (255, 180, 0),
                (255, 80, 0),
                (220, 0, 0),
            ])

            radius = random.randint(
                3, 8 if big else 5
            )

            self.particles.append([
                float(self.x),
                float(self.y),
                vx,
                vy,
                color,
                radius
            ])

        # Частицы дыма
        self.smoke = []

        for i in range(18 if big else 9):

            self.smoke.append([
                float(self.x + random.randint(-15, 15)),
                float(self.y + random.randint(-15, 15)),
                random.uniform(-1.5, 1.5),
                random.uniform(-3, -0.5),
                random.randint(12, 22)
            ])

    def update(self):

        for p in self.particles:

            p[0] += p[2]
            p[1] += p[3]

            p[2] *= 0.96
            p[3] *= 0.96

            p[3] += 0.08

            p[5] *= 0.96

        for s in self.smoke:

            s[0] += s[2]
            s[1] += s[3]

            s[4] *= 0.98

    def draw(self, screen):

        elapsed = pygame.time.get_ticks() - self.start_time

        progress = min(
            elapsed / self.duration,
            1
        )

        # Большая центральная вспышка
        if elapsed < 180:

            radius = int(
                (1 - elapsed / 180) *
                (65 if self.big else 35)
            )

            if radius > 0:

                pygame.draw.circle(
                    screen,
                    (255, 255, 180),
                    (int(self.x), int(self.y)),
                    radius
                )

        # Огненные частицы
        for p in self.particles:

            x, y, vx, vy, color, radius = p

            if radius > 1:

                pygame.draw.circle(
                    screen,
                    color,
                    (int(x), int(y)),
                    max(1, int(radius))
                )

        # Дым
        for s in self.smoke:

            x, y, vx, vy, radius = s

            if radius > 2:

                smoke_color = (
                    65, 65, 65
                )

                pygame.draw.circle(
                    screen,
                    smoke_color,
                    (int(x), int(y)),
                    int(radius)
                )

        # Оранжевое внутреннее свечение
        if elapsed < 350:

            radius = int(
                (1 - elapsed / 350) *
                (40 if self.big else 22)
            )

            if radius > 0:

                pygame.draw.circle(
                    screen,
                    (255, 100, 0),
                    (int(self.x), int(self.y)),
                    radius
                )

    def finished(self):

        return (
            pygame.time.get_ticks() - self.start_time
            > self.duration
        )


# ==========================
# ОСНОВНАЯ ИГРА
# ==========================

def ExecGame():

    global scores

    scores = 0
    lives = MAX_LIVES
    has_armor = False
    invulnerable_until = 0

    screen = pygame.display.set_mode(
        (SCREEN_WIDTH, SCREEN_HEIGHT)
    )

    pygame.display.set_caption(
        "Retro Air Battle"
    )

    clock = pygame.time.Clock()

    player = Player()

    enemies = pygame.sprite.Group()
    clouds = pygame.sprite.Group()
    bullets = pygame.sprite.Group()
    drops = pygame.sprite.Group()

    explosions = []

    ADDENEMY = pygame.USEREVENT + 1
    ADDCLOUD = pygame.USEREVENT + 2
    ADDDROP = pygame.USEREVENT + 3

    pygame.time.set_timer(ADDENEMY, 500)
    pygame.time.set_timer(ADDCLOUD, 1200)
    pygame.time.set_timer(ADDDROP, 6500)

    last_shot = 0
    SHOOT_DELAY = 200

    game_over = False
    game_over_time = 0

    running = True

    font = pygame.font.SysFont("Arial", 30)
    big_font = pygame.font.SysFont("Arial", 65, bold=True)

    # ==========================
    # ИГРОВОЙ ЦИКЛ
    # ==========================

    while running:

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    running = False

            if event.type == ADDENEMY and not game_over:

                enemies.add(Enemy())

            if event.type == ADDCLOUD and not game_over:

                clouds.add(Cloud())

            if event.type == ADDDROP and not game_over:

                drops.add(Drop())

        keys = pygame.key.get_pressed()

        # ==========================
        # ДВИЖЕНИЕ САМОЛЁТА
        # ==========================

        if not game_over:

            player.update(keys)

            # ==========================
            # СТРЕЛЬБА
            # ==========================

            now = pygame.time.get_ticks()

            if keys[pygame.K_SPACE]:

                if now - last_shot >= SHOOT_DELAY:

                    bullet = Bullet(
                        player.rect.midright
                    )

                    bullets.add(bullet)

                    last_shot = now

        # ==========================
        # ОБНОВЛЕНИЕ ОБЪЕКТОВ
        # ==========================

        clouds.update()

        if not game_over:

            enemies.update()
            bullets.update()
            drops.update()

        # ==========================
        # ПОПАДАНИЕ ПУЛИ
        # ==========================

        if not game_over:

            for bullet in list(bullets):

                for enemy in list(enemies):

                    # Учитываем движение и пули, и ракеты
                    bullet_path = bullet.rect.union(
                        bullet.old_rect
                    )

                    enemy_path = enemy.rect.union(
                        enemy.rect.move(enemy.speed, 0)
                    )

                    if bullet_path.colliderect(enemy_path):

                        # Взрыв на месте попадания
                        explosions.append(
                            Explosion(
                                enemy.rect.center,
                                big=False
                            )
                        )

                        enemy.kill()
                        bullet.kill()

                        scores += 10

                        break

        # ==========================
        # ПОДБОР ДРОПОВ
        # ==========================

        if not game_over:

            picked_drops = pygame.sprite.spritecollide(
                player,
                drops,
                True
            )

            for drop in picked_drops:
                if drop.kind == "heart":
                    if lives < MAX_LIVES:
                        lives += 1
                elif drop.kind == "armor":
                    has_armor = True

        # ==========================
        # СТОЛКНОВЕНИЕ САМОЛЁТА
        # ==========================

        if not game_over:

            now = pygame.time.get_ticks()

            hit = pygame.sprite.spritecollideany(
                player,
                enemies
            )

            if hit and now >= invulnerable_until:

                hit.kill()

                if has_armor:
                    has_armor = False
                    invulnerable_until = now + 1000
                    explosions.append(
                        Explosion(
                            player.rect.center,
                            big=False
                        )
                    )
                else:
                    lives -= 1
                    invulnerable_until = now + 1200

                    if lives <= 0:
                        explosions.append(
                            Explosion(
                                player.rect.center,
                                big=True
                            )
                        )

                        # Самолёт скрываем только после столкновения
                        game_over = True

                        game_over_time = pygame.time.get_ticks()

                        pygame.time.set_timer(ADDENEMY, 0)
                        pygame.time.set_timer(ADDCLOUD, 0)
                        pygame.time.set_timer(ADDDROP, 0)
                    else:
                        explosions.append(
                            Explosion(
                                player.rect.center,
                                big=False
                            )
                        )

        # ==========================
        # ОБНОВЛЕНИЕ ВЗРЫВОВ
        # ==========================

        for explosion in explosions:

            explosion.update()

        explosions = [
            e for e in explosions
            if not e.finished()
        ]

        # ==========================
        # ОТРИСОВКА
        # ==========================

        screen.fill(SKY)

        # Облака
        for cloud in clouds:

            screen.blit(
                cloud.surf,
                cloud.rect
            )

        # Дропы
        for drop in drops:

            screen.blit(
                drop.surf,
                drop.rect
            )

        # Ракеты
        for enemy in enemies:

            screen.blit(
                enemy.surf,
                enemy.rect
            )

        # САМОЛЁТ
        # Во время игры самолёт всегда виден
        if not game_over:

            screen.blit(
                player.surf,
                player.rect
            )

            if has_armor:
                pygame.draw.ellipse(
                    screen,
                    (30, 144, 255),
                    player.rect.inflate(16, 16),
                    3
                )

        # Пули
        for bullet in bullets:

            screen.blit(
                bullet.surf,
                bullet.rect
            )

        # Взрывы
        for explosion in explosions:

            explosion.draw(screen)

        # Жизни и броня
        lives_text = font.render(
            "LIVES: " + str(lives),
            True,
            (180, 0, 0)
        )

        screen.blit(
            lives_text,
            (20, 20)
        )

        if has_armor:
            armor_text = font.render(
                "ARMOR: ON",
                True,
                (0, 90, 200)
            )
            screen.blit(
                armor_text,
                (20, 55)
            )

        # Очки
        score_text = font.render(
            "SCORE: " + str(scores),
            True,
            (0, 0, 150)
        )

        screen.blit(
            score_text,
            (SCREEN_WIDTH - 180, 20)
        )

        # ==========================
        # GAME OVER
        # ==========================

        if game_over:

            game_over_text = big_font.render(
                "GAME OVER",
                True,
                (255, 0, 0)
            )

            rect = game_over_text.get_rect(
                center=(
                    SCREEN_WIDTH // 2,
                    SCREEN_HEIGHT // 2
                )
            )

            screen.blit(
                game_over_text,
                rect
            )

            if pygame.time.get_ticks() - game_over_time > 1800:

                if len(explosions) == 0:
                    running = False

        pygame.display.flip()

        clock.tick(60)

    pygame.time.set_timer(ADDENEMY, 0)
    pygame.time.set_timer(ADDCLOUD, 0)
    pygame.time.set_timer(ADDDROP, 0)


# ==========================
# ЗАПУСК
# ==========================

if __name__ == "__main__":

    ExecGame()

    pygame.quit()