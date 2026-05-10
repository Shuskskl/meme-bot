# Telegram Meme Bot (@shusksklmemobot)

Бот для создания мемов в Telegram. Отправьте картинку и текст — получите мем со шрифтом Impact и обводкой.

## Возможности
- Текст снизу: `Текст`
- Текст сверху и снизу: `Верх | Низ`
- Авто-подбор размера шрифта
- Перенос строк по словам
- Обводка текста

## Технологии
- Python 3.12
- aiogram 3.x
- Pillow

## Запуск
```bash
pip install -r requirements.txt
# Создать .env с BOT_TOKEN
python bot.py
