import random
import math
from PIL import Image, ImageDraw

# Параметры фейерверка
num_rays = 10
center_x, center_y = 250, 250
length = 100

# Создание изображения
image = Image.new("RGBA", (500, 500), (0, 0, 0, 255))
draw = ImageDraw.Draw(image)

# Рисование лучей
for i in range(num_rays):
    angle = 2 * math.pi * i / num_rays
    end_x = center_x + int(length * random.uniform(0.5, 1) * math.cos(angle))
    end_y = center_y + int(length * random.uniform(0.5, 1) * math.sin(angle))
    color = (255, random.randint(0, 255), random.randint(0, 255), 255)
    draw.line((center_x, center_y, end_x, end_y), fill=color, width=3)

# Сохранение изображения
image.save("firework.png")
image.show()
