"""
Telegram Meme Bot (@shusksklmemobot)
Автор: Артём Д.
Версия: 1.1
Описание: Бот накладывает текст на изображение в стиле мемов.
Поддерживает верхний и нижний текст через разделитель |,
автоматический подбор шрифта, перенос строк и обводку.
"""

import os
import asyncio
import logging
from io import BytesIO

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from dotenv import load_dotenv

from PIL import Image, ImageDraw, ImageFont

# Загружаем токен
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")

# Логирование
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Бот и диспетчер
bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()


def get_font(size: int):
    """Загружает шрифт"""
    font_paths = [
        "Impact.ttf",
        "C:/Windows/Fonts/impact.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
    ]
    for path in font_paths:
        try:
            return ImageFont.truetype(path, size)
        except (OSError, IOError):
            continue
    try:
        return ImageFont.truetype("arial.ttf", size)
    except (OSError, IOError):
        pass
    return ImageFont.load_default()


def draw_outlined_text(draw, text, position, font, text_color="white", outline_color="black", width=3):
    """Рисует текст с обводкой"""
    x, y = position
    for dx in range(-width, width + 1):
        for dy in range(-width, width + 1):
            if dx == 0 and dy == 0:
                continue
            draw.text((x + dx, y + dy), text, font=font, fill=outline_color)
    draw.text((x, y), text, font=font, fill=text_color)


def wrap_text(text, font, max_width):
    """Переносит текст на строки"""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        test = current + " " + word if current else word
        if font.getbbox(test)[2] <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines if lines else [""]


def create_meme(image_bytes, text):
    """Создает мем с автоматическим подбором размера шрифта"""
    img = Image.open(image_bytes).convert("RGB")
    w, h = img.size
    draw = ImageDraw.Draw(img)

    margin = int(h * 0.04)  # отступ снизу 4% от высоты
    max_w = w - int(w * 0.1)  # max ширина текста (90% от ширины картинки)
    max_text_height = int(h * 0.35)  # текст может занять не больше 35% высоты картинки

    text = text.upper()

    # Начинаем с большого шрифта и уменьшаем пока не влезет
    font_size = h // 6  # начинаем с 1/6 высоты

    while font_size > 15:
        font = get_font(font_size)
        lines = wrap_text(text, font, max_w)
        text_height = (font_size + 5) * len(lines)

        if text_height <= max_text_height:
            # Влезает! Рисуем
            y = h - text_height - margin
            for line in lines:
                line_width = font.getbbox(line)[2] - font.getbbox(line)[0]
                x = (w - line_width) // 2
                draw_outlined_text(draw, line, (x, y), font)
                y += font_size + 5

            output = BytesIO()
            img.save(output, format="JPEG", quality=95)
            output.seek(0)
            return output

        font_size -= 2  # уменьшаем шрифт и пробуем снова

    # Если даже минимальный не влез — рисуем минимальным
    font = get_font(15)
    lines = wrap_text(text, font, max_w)
    y = h - (20 * len(lines)) - margin
    for line in lines:
        line_width = font.getbbox(line)[2] - font.getbbox(line)[0]
        x = (w - line_width) // 2
        draw_outlined_text(draw, line, (x, y), font)
        y += 20

    output = BytesIO()
    img.save(output, format="JPEG", quality=95)
    output.seek(0)
    return output


@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "👋 <b>Привет! Я бот для создания мемов!</b>\n\n"
        "Просто отправь мне фото с текстом, и я добавлю его снизу!\n\n"
        "Команда /help — инструкция"
    )


@dp.message(Command("help"))
async def cmd_help(message: types.Message):
    await message.answer(
        "📖 <b>Как создать мем:</b>\n\n"
        "1. Отправь мне картинку\n"
        "2. В подписи напиши любой текст\n"
        "3. Я размещу его снизу картинки\n\n"
        "Текст автоматически подберет размер:\n"
        "• Одно слово — крупно\n"
        "• Много слов — помельче, но всё влезет\n\n"
        "Пример: <code>Когда запустил бота и он работает</code>"
    )


@dp.message(F.photo)
async def handle_photo(message: types.Message):
    if not message.caption:
        await message.reply("❌ Напиши текст в подписи к фото")
        return

    text = message.caption.strip()

    status = await message.reply("⏳ Создаю мем...")

    try:
        photo = message.photo[-1]
        file = await bot.get_file(photo.file_id)
        img_bytes = BytesIO()
        await bot.download_file(file.file_path, img_bytes)
        img_bytes.seek(0)

        meme = create_meme(img_bytes, text)

        await message.reply_photo(
            photo=types.BufferedInputFile(file=meme.getvalue(), filename="meme.jpg"),
            caption=f"✅ <code>{text}</code>"
        )
        await status.delete()
    except Exception as e:
        await status.edit_text(f"❌ Ошибка: {e}")


async def main():
    print("Бот запущен! Ctrl+C для остановки")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())