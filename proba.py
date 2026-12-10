import pygame
import sys

# Инициализация Pygame
pygame.init()

# Размеры экрана
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

# Цвет фона
BACKGROUND_COLOR = (0, 0, 0)  # Черный фон

# Класс анимации салюта
class Firework(pygame.sprite.Sprite):
    def __init__(self, pos):
        super(Firework, self).__init__()
        self.frames = [pygame.transform.scale(pygame.image.load(f"firework_{i}.png").convert_alpha(), (200, 200)) for i in range(1, 6)]
        self.current_frame = 0
        self.image = self.frames[self.current_frame]
        self.rect = self.image.get_rect(center=pos)
        self.last_update = pygame.time.get_ticks()
        self.frame_rate = 100  # Скорость смены кадров в миллисекундах

    def update(self):
        now = pygame.time.get_ticks()
        if now - self.last_update > self.frame_rate:
            self.last_update = now
            self.current_frame += 1
            if self.current_frame >= len(self.frames):
                self.kill()  # Удалить спрайт после завершения анимации
            else:
                self.image = self.frames[self.current_frame]
                self.rect = self.image.get_rect(center=self.rect.center)

# Создание экрана
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Firework Animation")

# Группа спрайтов для фейерверков
fireworks = pygame.sprite.Group()

# Создание фейерверка сразу при запуске программы
initial_firework = Firework((SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
fireworks.add(initial_firework)

# Основной цикл
running = True
clock = pygame.time.Clock()
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Обновление группы спрайтов
    fireworks.update()

    # Отрисовка фона
    screen.fill(BACKGROUND_COLOR)

    # Отрисовка всех спрайтов
    for firework in fireworks:
        screen.blit(firework.image, firework.rect)

    # Обновление экрана
    pygame.display.flip()

    # Ограничение частоты кадров
    clock.tick(30)

pygame.quit()
sys.exit()


