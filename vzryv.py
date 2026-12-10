import pygame
import math
import random

SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 600

NUM_RAYS = 30
EXPLOSION_DURATION = 50  # Длительность анимации взрыва в миллисекундах
MAX_RUNTIME = 500         # Максимальное общее время работы в миллисекундах

class Explosion(pygame.sprite.Sprite):
    def __init__(self, center):
        super(Explosion, self).__init__()
        self.center_x, self.center_y = center
        self.rays = []
        for i in range(NUM_RAYS):
            angle = 2 * math.pi * i / NUM_RAYS
            length = random.uniform(50, min(SCREEN_WIDTH, SCREEN_HEIGHT) / 2)
            end_x = self.center_x + length * math.cos(angle)
            end_y = self.center_y + length * math.sin(angle)
            color = (255, random.randint(0, 255), random.randint(0, 255))
            self.rays.append(((self.center_x, self.center_y), (end_x, end_y), color))
        self.start_time = pygame.time.get_ticks()

    def update(self):
        now = pygame.time.get_ticks()
        if now - self.start_time > EXPLOSION_DURATION:
            self.kill()

    def blit(self, screen):
        for ray in self.rays:
            pygame.draw.line(screen, ray[2], ray[0], ray[1], 3)


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    clock = pygame.time.Clock()
    vzr_sprites = pygame.sprite.Group()

    running = True
    start_time = pygame.time.get_ticks()

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        screen.fill((0, 0, 0))  # Чёрный фон

        # Создание взрыва в центре экрана
        if pygame.time.get_ticks() - start_time < MAX_RUNTIME:
            if len(vzr_sprites) == 0:
                explosion = Explosion((SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
                vzr_sprites.add(explosion)  # Добавляем взрыв в группу спрайтов

        vzr_sprites.update()
        for sprite in vzr_sprites:
            sprite.blit(screen)

        pygame.display.flip()
        clock.tick(30)

    pygame.quit()

if __name__ == "__main__":
    main()







