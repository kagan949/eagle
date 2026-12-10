import pygame
import random
import math

# Определение размеров экрана
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 600

# Определение параметров взрыва
NUM_RAYS = 50
FIREWORK_DURATION = 500  # Длительность анимации взрыва в миллисекундах
FIREWORK_INTERVAL = 100    # Интервал появления новых взрывов в миллисекундах
MAX_RUNTIME = 4000         # Максимальное общее время работы в миллисекундах

class Explosion(pygame.sprite.Sprite):
    def __init__(self, pos):
        super(Explosion, self).__init__()
        self.center_x, self.center_y = pos
        self.rays = []
        for i in range(NUM_RAYS):
            angle = 2 * math.pi * i / NUM_RAYS
            length = random.uniform(10, 50)
            end_x = self.center_x + length * math.cos(angle)
            end_y = self.center_y + length * math.sin(angle)
            color = (255, random.randint(100, 255), 0)  # Оранжевый цвет для взрыва
            self.rays.append(((self.center_x, self.center_y), (end_x, end_y), color))
        self.start_time = pygame.time.get_ticks()

    def update(self):
        now = pygame.time.get_ticks()
        if now - self.start_time > FIREWORK_DURATION:
            self.kill()

    def draw(self, screen):
        for ray in self.rays:
            pygame.draw.line(screen, ray[2], ray[0], ray[1], 3)

# Инициализация Pygame
pygame.init()

# Создаем окно
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Explosion Example")

# Создаем группу для всех спрайтов
explosions = pygame.sprite.Group()

# Основной игровой цикл
running = True
clock = pygame.time.Clock()
start_time = pygame.time.get_ticks()  # Время начала работы программы
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    current_time = pygame.time.get_ticks()  # Текущее время
    if current_time - start_time < MAX_RUNTIME:  # Проверяем, не превышено ли максимальное время работы
        if current_time % FIREWORK_INTERVAL == 0:  # Появление нового взрыва через определенный интервал времени
            explosion_pos = (random.randint(0, SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT))  # Случайная позиция на экране
            explosion = Explosion(explosion_pos)
            explosions.add(explosion)

    screen.fill((0, 0, 0))  # Заполняем экран черным цветом

    # Обновляем и рисуем все спрайты
    explosions.update()
    for explosion in explosions:
        explosion.draw(screen)

    pygame.display.flip()
    clock.tick(60)  # Установите желаемую частоту кадров

pygame.quit()







