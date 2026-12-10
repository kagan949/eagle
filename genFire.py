from PIL import Image, ImageDraw
import random


def create_firework_frame(frame_number, size=(1200, 600)):
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Центр фейерверка
    center_x = size[0] // 2
    center_y = size[1] // 2

    # Рисование фейерверка с разными количеством лучей и длиной
    num_rays = 10 + frame_number * 2
    length = 60 + frame_number * 5

    for i in range(num_rays):
        angle = 2 * 3.14 * i / num_rays
        end_x = center_x + int(length * random.uniform(0.5, 1) * 3.14)
        end_y = center_y + int(length * random.uniform(0.5, 1) * 3.14)
        color = (255, random.randint(0, 255), random.randint(0, 255), 255)
        draw.line((center_x, center_y, end_x, end_y), fill=color, width=3)

    return img


# Генерация кадров анимации
frames = [create_firework_frame(i) for i in range(6)]

# Сохранение кадров как изображений
for i, frame in enumerate(frames):
    frame.save(f"firework_{i + 1}.png")
