import pygame
import random
import math
import json
import os
import traceback
from pygame.locals import *

pygame.init()

SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 600

SAVE_FILE = "highscore.json"
scores = 0
best_score = 0
MAX_LIVES = 3
BOSS_SCORE = 500
last_error_msg = ""

# Цвета
SKY_BLUE = (135, 206, 250)
YELLOW = (255, 255, 0)
RED = (255, 0, 0)

# Карты (темы неба и палитры при переходе после победы над боссом)
MAPS = [
    {
        "name": "День",
        "sky": (135, 206, 250),
        "cloud_tint": None,
    },
    {
        "name": "Закат",
        "sky": (245, 145, 85),
        "cloud_tint": (255, 210, 180),
    },
    {
        "name": "Ночь",
        "sky": (25, 35, 75),
        "cloud_tint": (90, 105, 145),
    },
]


def load_best_score():
    global best_score
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                best_score = int(data.get("best_score", 0))
        except (ValueError, OSError):
            best_score = 0


def save_best_score():
    global best_score, scores
    if scores > best_score:
        best_score = scores
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(
                {"best_score": best_score, "last_score": scores},
                f,
                ensure_ascii=False,
                indent=2
            )
    except OSError:
        pass


# Начисление очков
def increase_scores(points=10):
    global scores, best_score
    scores += points
    if scores > best_score:
        best_score = scores


def safe_load_image(filename, fallback_size, fallback_color, colorkey=None):
    if os.path.exists(filename):
        try:
            img = pygame.image.load(filename)
            if colorkey is not None:
                img = img.convert()
                img.set_colorkey(colorkey, RLEACCEL)
            else:
                img = img.convert_alpha()
            return img
        except pygame.error as e:
            print(f"[WARN] Ошибка загрузки {filename}: {e}")
    else:
        print(f"[WARN] Файл не найден: {filename}")

    surf = pygame.Surface(fallback_size, pygame.SRCALPHA)
    surf.fill(fallback_color)
    return surf


# Фон меню
def draw_menu_background(screen):
    if os.path.exists("background.jpg"):
        try:
            background = pygame.image.load("background.jpg").convert()
            background = pygame.transform.scale(background, (SCREEN_WIDTH, SCREEN_HEIGHT))
            screen.blit(background, (0, 0))
            return
        except pygame.error as e:
            print(f"[WARN] Ошибка background.jpg: {e}")

    screen.fill((25, 45, 85))


# Кнопка
class Button:
    def __init__(self, text, pos, bg=(0, 0, 0),
                 hover_color=(100, 100, 100)):

        self.x, self.y = pos
        self.font = pygame.font.Font(None, 30)
        self.text_str = text
        self.bg = bg
        self.hover_color = hover_color

        self.text = self.font.render(text, True, (255, 255, 255))
        self.rect = pygame.Rect(
            self.x, self.y,
            max(150, self.text.get_width() + 20),
            self.text.get_height() + 20
        )

    def draw(self, screen):
        color = self.hover_color if self.rect.collidepoint(
            pygame.mouse.get_pos()
        ) else self.bg

        pygame.draw.rect(screen, color, self.rect)
        screen.blit(
            self.text,
            self.text.get_rect(center=self.rect.center)
        )

    def is_clicked(self, event):
        return (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.rect.collidepoint(event.pos)
        )


# Игрок
class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()

        self.surf = safe_load_image("jet.png", (70, 40), (0, 220, 120))
        self.rect = self.surf.get_rect(
            center=(100, SCREEN_HEIGHT // 2)
        )
        self.speed = 8

    def update(self, keys):

        if keys[K_UP]:
            self.rect.y -= self.speed

        if keys[K_DOWN]:
            self.rect.y += self.speed

        if keys[K_LEFT]:
            self.rect.x -= self.speed

        if keys[K_RIGHT]:
            self.rect.x += self.speed

        self.rect.clamp_ip(
            pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)
        )


# Ракета
class Enemy(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()

        self.surf = safe_load_image("missile.png", (50, 22), (220, 40, 40))
        self.rect = self.surf.get_rect(
            center=(
                random.randint(SCREEN_WIDTH + 50, SCREEN_WIDTH + 150),
                random.randint(30, SCREEN_HEIGHT - 30)
            )
        )
        self.speed = random.randint(5, 10)

    def update(self):
        self.rect.x -= self.speed

        if self.rect.right < 0:
            self.kill()


# Босс на 500 очках
class Boss(pygame.sprite.Sprite):
    def __init__(self, map_num=1):
        super().__init__()

        self.surf = pygame.Surface((150, 110), pygame.SRCALPHA)
        pygame.draw.polygon(
            self.surf,
            (170, 30, 30),
            [(145, 55), (90, 12), (15, 22), (30, 55), (15, 88), (90, 98)]
        )
        pygame.draw.polygon(
            self.surf,
            (255, 180, 0),
            [(145, 55), (90, 12), (15, 22), (30, 55), (15, 88), (90, 98)],
            3
        )
        pygame.draw.circle(self.surf, (80, 220, 255), (85, 55), 16)
        pygame.draw.circle(self.surf, (255, 255, 255), (85, 55), 16, 2)

        self.rect = self.surf.get_rect(
            center=(SCREEN_WIDTH - 130, SCREEN_HEIGHT // 2)
        )

        self.max_hp = 20 + map_num * 5
        self.hp = self.max_hp
        self.dir_y = 1
        self.speed_y = 3 + map_num
        self.last_shot = pygame.time.get_ticks()
        self.shot_delay = max(650, 1100 - map_num * 100)

    def update(self):
        self.rect.y += self.dir_y * self.speed_y
        if self.rect.top <= 40:
            self.rect.top = 40
            self.dir_y = 1
        elif self.rect.bottom >= SCREEN_HEIGHT - 40:
            self.rect.bottom = SCREEN_HEIGHT - 40
            self.dir_y = -1

    def can_shoot(self):
        now = pygame.time.get_ticks()
        if now - self.last_shot >= self.shot_delay:
            self.last_shot = now
            return True
        return False

    def draw_hp_bar(self, screen):
        bar_w = 240
        bar_h = 16
        x = (SCREEN_WIDTH - bar_w) // 2
        y = 20
        pygame.draw.rect(screen, (60, 60, 60), (x, y, bar_w, bar_h))
        hp_w = max(0, int(bar_w * (self.hp / self.max_hp)))
        pygame.draw.rect(screen, (220, 20, 20), (x, y, hp_w, bar_h))
        pygame.draw.rect(screen, (255, 255, 255), (x, y, bar_w, bar_h), 2)


# Снаряд босса
class BossBullet(pygame.sprite.Sprite):
    def __init__(self, pos):
        super().__init__()
        self.surf = pygame.Surface((26, 12), pygame.SRCALPHA)
        pygame.draw.ellipse(self.surf, (255, 80, 0), (0, 0, 26, 12))
        pygame.draw.ellipse(self.surf, (255, 240, 120), (4, 2, 18, 8))
        self.rect = self.surf.get_rect(center=pos)
        self.speed = 9

    def update(self):
        self.rect.x -= self.speed
        if self.rect.right < 0:
            self.kill()


# Дроп с неба (сердце и броня)
class Drop(pygame.sprite.Sprite):
    def __init__(self, kind=None):
        super().__init__()

        self.kind = kind if kind else random.choice(["heart", "armor"])

        self.surf = pygame.Surface((32, 32), pygame.SRCALPHA)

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
                random.randint(150, SCREEN_WIDTH - 100),
                -20
            )
        )

        self.speed_y = random.randint(3, 5)
        self.speed_x = random.choice([-1, 0, 1])

    def update(self):
        self.rect.y += self.speed_y
        self.rect.x += self.speed_x

        if self.rect.top > SCREEN_HEIGHT:
            self.kill()


# ПУЛЯ
class Bullet(pygame.sprite.Sprite):
    def __init__(self, pos):
        super().__init__()

        self.surf = pygame.Surface((30, 10), pygame.SRCALPHA)

        pygame.draw.ellipse(
            self.surf,
            YELLOW,
            (0, 0, 30, 10)
        )

        pygame.draw.ellipse(
            self.surf,
            RED,
            (0, 0, 30, 10),
            2
        )

        self.rect = self.surf.get_rect(center=pos)

        self.speed = 18

    def update(self):
        self.rect.x += self.speed

        if self.rect.left > SCREEN_WIDTH:
            self.kill()


# Облако
class Cloud(pygame.sprite.Sprite):
    def __init__(self, tint=None):
        super().__init__()

        self.surf = safe_load_image("cloud.png", (90, 45), (240, 240, 240), colorkey=(0, 0, 0))

        if tint is not None:
            tinted = self.surf.copy()
            tint_surf = pygame.Surface(tinted.get_size())
            tint_surf.fill(tint)
            tinted.blit(tint_surf, (0, 0), special_flags=pygame.BLEND_MULT)
            tinted.set_colorkey((0, 0, 0), RLEACCEL)
            self.surf = tinted

        self.rect = self.surf.get_rect(
            center=(
                random.randint(SCREEN_WIDTH + 20, SCREEN_WIDTH + 100),
                random.randint(0, SCREEN_HEIGHT)
            )
        )

    def update(self):
        self.rect.x -= 5

        if self.rect.right < 0:
            self.kill()


# Взрыв
class Explosion(pygame.sprite.Sprite):
    def __init__(self, pos):
        super().__init__()

        self.x, self.y = pos
        self.start_time = pygame.time.get_ticks()

        self.rays = []

        for i in range(30):
            angle = 2 * math.pi * i / 30
            length = random.randint(20, 70)

            end_x = self.x + length * math.cos(angle)
            end_y = self.y + length * math.sin(angle)

            color = (
                255,
                random.randint(50, 255),
                random.randint(0, 100)
            )

            self.rays.append(
                ((self.x, self.y), (end_x, end_y), color)
            )

    def update(self):
        if pygame.time.get_ticks() - self.start_time > 400:
            self.kill()

    def draw(self, screen):
        for ray in self.rays:
            pygame.draw.line(
                screen,
                ray[2],
                ray[0],
                ray[1],
                3
            )


# Фейерверк
def showFire(screen):

    clock = pygame.time.Clock()
    start_time = pygame.time.get_ticks()

    fireworks = []

    running = True

    while running:

        for event in pygame.event.get():
            if event.type == QUIT:
                save_best_score()
                pygame.quit()
                raise SystemExit

        if pygame.time.get_ticks() - start_time > 2500:
            running = False

        if random.randint(1, 5) == 1:
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(0, SCREEN_HEIGHT)

            rays = []

            for i in range(30):
                angle = 2 * math.pi * i / 30
                length = random.randint(50, 150)

                end_x = x + length * math.cos(angle)
                end_y = y + length * math.sin(angle)

                color = (
                    255,
                    random.randint(0, 255),
                    random.randint(0, 255)
                )

                rays.append(((x, y), (end_x, end_y), color))

            fireworks.append(
                (pygame.time.get_ticks(), rays)
            )

        screen.fill((0, 0, 0))

        now = pygame.time.get_ticks()

        for start, rays in fireworks[:]:
            if now - start > 1000:
                fireworks.remove((start, rays))
                continue

            for ray in rays:
                pygame.draw.line(
                    screen, ray[2], ray[0], ray[1], 3
                )

        pygame.display.flip()
        clock.tick(30)


# Основная игра
def game(level):
    global scores, last_error_msg

    try:
        lives = MAX_LIVES
        has_armor = False
        invulnerable_until = 0

        map_index = 0
        next_boss_score = BOSS_SCORE
        boss_defeated_this_map = False

        boss_group = pygame.sprite.GroupSingle()
        boss_bullets = pygame.sprite.Group()

        screen = pygame.display.set_mode(
            (SCREEN_WIDTH, SCREEN_HEIGHT)
        )

        pygame.display.set_caption("Самолёт против ракет")

        clock = pygame.time.Clock()

        player = Player()

        enemies = pygame.sprite.Group()
        bullets = pygame.sprite.Group()
        clouds = pygame.sprite.Group()
        drops = pygame.sprite.Group()
        explosions = pygame.sprite.Group()

        all_sprites = pygame.sprite.Group()
        all_sprites.add(player)

        ADDENEMY = pygame.USEREVENT + 1
        ADDCLOUD = pygame.USEREVENT + 2
        ADDDROP = pygame.USEREVENT + 3

        pygame.time.set_timer(ADDENEMY, max(120, 350 // level))
        pygame.time.set_timer(ADDCLOUD, 1000)
        pygame.time.set_timer(ADDDROP, 6000)

        last_shot = 0
        SHOOT_DELAY = 200

        running = True

        font = pygame.font.SysFont(None, 36)

        while running:

            current_map = MAPS[map_index % len(MAPS)]
            sky_color = current_map["sky"]
            cloud_tint = current_map["cloud_tint"]

            for event in pygame.event.get():

                if event.type == QUIT:
                    save_best_score()
                    pygame.quit()
                    raise SystemExit

                if event.type == KEYDOWN:
                    if event.key == K_ESCAPE:
                        running = False

                if event.type == ADDENEMY:
                    enemy = Enemy()
                    enemies.add(enemy)
                    all_sprites.add(enemy)

                if event.type == ADDCLOUD:
                    cloud = Cloud(tint=cloud_tint)
                    clouds.add(cloud)
                    all_sprites.add(cloud)

                if event.type == ADDDROP:
                    drop = Drop()
                    drops.add(drop)
                    all_sprites.add(drop)

            # Появление босса при достижении порога очков (500, 1000, 1500...)
            if boss_group.sprite is None and not boss_defeated_this_map and scores >= next_boss_score:
                boss = Boss(map_num=map_index + 1)
                boss_group.add(boss)
                all_sprites.add(boss)

            keys = pygame.key.get_pressed()
            player.update(keys)

            # ==================================
            # СТРЕЛЬБА ПРОБЕЛОМ
            # ==================================

            now = pygame.time.get_ticks()

            if keys[pygame.K_SPACE]:

                if now - last_shot >= SHOOT_DELAY:

                    bullet = Bullet(player.rect.midright)
                    bullets.add(bullet)
                    all_sprites.add(bullet)

                    last_shot = now

            # ==================================
            # ОБНОВЛЕНИЕ СПРАЙТОВ
            # ==================================

            enemies.update()
            bullets.update()
            clouds.update()
            drops.update()
            boss_group.update()
            boss_bullets.update()
            explosions.update()

            if boss_group.sprite and boss_group.sprite.can_shoot():
                b_bullet = BossBullet(boss_group.sprite.rect.midleft)
                boss_bullets.add(b_bullet)
                all_sprites.add(b_bullet)

            # ==================================
            # ПОПАДАНИЕ ПУЛИ В РАКЕТУ И БОССА
            # ==================================

            hits = pygame.sprite.groupcollide(
                enemies,
                bullets,
                True,
                True
            )

            for enemy in hits:
                increase_scores(10)
                explosion = Explosion(enemy.rect.center)
                explosions.add(explosion)

            if boss_group.sprite:
                boss_hits = pygame.sprite.spritecollide(boss_group.sprite, bullets, True)
                if boss_hits:
                    boss_group.sprite.hp -= len(boss_hits)
                    for b in boss_hits:
                        explosions.add(Explosion(b.rect.center))

                    if boss_group.sprite.hp <= 0:
                        explosions.add(Explosion(boss_group.sprite.rect.center))
                        boss_group.sprite.kill()
                        increase_scores(100)
                        boss_defeated_this_map = True

                        # Автоматический переход на следующую карту после победы над боссом
                        pygame.time.set_timer(ADDENEMY, 0)
                        pygame.time.set_timer(ADDCLOUD, 0)
                        pygame.time.set_timer(ADDDROP, 0)

                        showFire(screen)

                        map_index += 1
                        next_boss_score = scores + BOSS_SCORE
                        boss_defeated_this_map = False

                        enemies.empty()
                        bullets.empty()
                        boss_bullets.empty()
                        drops.empty()
                        player.rect.center = (100, SCREEN_HEIGHT // 2)

                        pygame.time.set_timer(ADDENEMY, max(120, 350 // level))
                        pygame.time.set_timer(ADDCLOUD, 1000)
                        pygame.time.set_timer(ADDDROP, 6000)
                        save_best_score()
                        continue

            # ==================================
            # ПОДБОР ДРОПОВ
            # ==================================

            picked_drops = pygame.sprite.spritecollide(player, drops, True)

            for drop in picked_drops:
                if drop.kind == "heart":
                    if lives < MAX_LIVES:
                        lives += 1
                elif drop.kind == "armor":
                    has_armor = True

            # ==================================
            # СТОЛКНОВЕНИЕ САМОЛЁТА С РАКЕТОЙ / БОССОМ / СНАРЯДОМ БОССА
            # ==================================

            now = pygame.time.get_ticks()

            hit_enemy = pygame.sprite.spritecollideany(player, enemies)
            hit_boss_bullet = pygame.sprite.spritecollideany(player, boss_bullets, True)
            hit_boss = boss_group.sprite is not None and player.rect.colliderect(boss_group.sprite.rect)

            if (hit_enemy or hit_boss_bullet or hit_boss) and now >= invulnerable_until:

                if hit_enemy:
                    hit_enemy.kill()

                explosion = Explosion(player.rect.center)
                explosions.add(explosion)

                if has_armor:
                    has_armor = False
                    invulnerable_until = now + 1000
                else:
                    lives -= 1
                    invulnerable_until = now + 1200

                    if lives <= 0:
                        screen.fill(sky_color)

                        for exp in explosions:
                            exp.draw(screen)

                        pygame.display.flip()
                        pygame.time.delay(500)

                        running = False
                        continue

            # ==================================
            # ОТРИСОВКА
            # ==================================

            screen.fill(sky_color)

            for cloud in clouds:
                screen.blit(cloud.surf, cloud.rect)

            for drop in drops:
                screen.blit(drop.surf, drop.rect)

            for enemy in enemies:
                screen.blit(enemy.surf, enemy.rect)

            if boss_group.sprite:
                screen.blit(boss_group.sprite.surf, boss_group.sprite.rect)
                boss_group.sprite.draw_hp_bar(screen)

            for b_bullet in boss_bullets:
                screen.blit(b_bullet.surf, b_bullet.rect)

            if player.alive():
                screen.blit(player.surf, player.rect)
                if has_armor:
                    pygame.draw.ellipse(
                        screen,
                        (30, 144, 255),
                        player.rect.inflate(16, 16),
                        3
                    )

            for bullet in bullets:
                screen.blit(bullet.surf, bullet.rect)

            for explosion in explosions:
                explosion.draw(screen)

            # Жизни, броня и текущая карта
            lives_text = font.render(
                "LIVES: " + str(lives),
                True,
                (200, 0, 0)
            )
            screen.blit(lives_text, (20, 20))

            map_text = font.render(
                "MAP: " + current_map["name"],
                True,
                (255, 255, 255) if map_index % len(MAPS) == 2 else (20, 20, 20)
            )
            screen.blit(map_text, (20, 55))

            if has_armor:
                armor_text = font.render(
                    "ARMOR: ON",
                    True,
                    (0, 90, 220)
                )
                screen.blit(armor_text, (20, 90))

            # Очки и рекорд
            score_text = font.render(
                "SCORE: " + str(scores),
                True,
                (255, 255, 255) if map_index % len(MAPS) == 2 else (0, 0, 255)
            )
            screen.blit(score_text, (SCREEN_WIDTH - 220, 20))

            best_in_game = font.render(
                "BEST: " + str(best_score),
                True,
                (120, 255, 120) if map_index % len(MAPS) == 2 else (0, 130, 0)
            )
            screen.blit(best_in_game, (SCREEN_WIDTH - 220, 55))

            pygame.display.flip()

            clock.tick(20 * level)

    except SystemExit:
        raise
    except Exception as e:
        last_error_msg = f"{type(e).__name__}: {e}"
        traceback.print_exc()

    finally:
        pygame.time.set_timer(ADDENEMY, 0)
        pygame.time.set_timer(ADDCLOUD, 0)
        pygame.time.set_timer(ADDDROP, 0)
        save_best_score()


# Главное меню
def main_menu():

    load_best_score()

    screen = pygame.display.set_mode(
        (SCREEN_WIDTH, SCREEN_HEIGHT)
    )

    pygame.display.set_caption("Моя первая игра")

    buttons = [
        Button("START", (500, 200), (0, 180, 0), (0, 120, 0)),
        Button("Уровень 1", (500, 250), (0, 100, 200), (0, 150, 255)),
        Button("Уровень 2", (500, 300), (0, 100, 200), (0, 150, 255)),
        Button("Уровень 3", (500, 350), (0, 100, 200), (0, 150, 255)),
        Button("EXIT", (500, 400), (200, 0, 0), (255, 0, 0))
    ]

    err_font = pygame.font.SysFont(None, 28)

    running = True

    while running:

        draw_menu_background(screen)

        if last_error_msg:
            err_surf = err_font.render("Ошибка в игре: " + last_error_msg, True, (255, 80, 80))
            screen.blit(err_surf, (20, 20))

        score_text = pygame.font.SysFont(None, 36).render(
            "SCORE: " + str(scores),
            True,
            (255, 255, 255)
        )

        best_text = pygame.font.SysFont(None, 36).render(
            "BEST: " + str(best_score),
            True,
            (120, 255, 120)
        )

        screen.blit(
            score_text,
            (SCREEN_WIDTH - 220, SCREEN_HEIGHT - 85)
        )

        screen.blit(
            best_text,
            (SCREEN_WIDTH - 220, SCREEN_HEIGHT - 50)
        )

        for button in buttons:
            button.draw(screen)

        for event in pygame.event.get():

            if event.type == QUIT:
                save_best_score()
                running = False

            elif event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    save_best_score()
                    running = False

            for button in buttons:

                if button.is_clicked(event):

                    if button.text_str == "START":
                        game(1)

                    elif "Уровень" in button.text_str:
                        level = int(button.text_str.split()[-1])
                        game(level)

                    elif button.text_str == "EXIT":
                        save_best_score()
                        running = False

        pygame.display.flip()

    save_best_score()
    pygame.quit()


if __name__ == "__main__":
    main_menu()