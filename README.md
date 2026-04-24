# YouTube Comments Parser

Парсер комментариев YouTube без использования API.

## Возможности

- Сбор комментариев без API-ключа
- Фильтрация по дате (последние 3 месяца)
- Поддержка прокси
- Использование cookies для обхода блокировок
- Экспорт в CSV

## Установка

```bash
pip install yt-dlp
```

## Использование

1. Откройте `yt_parser_no_api.py` и измените настройки в блоке `--- НАСТРОЙКИ ---`:

```python
VIDEO_URL = "https://www.youtube.com/watch?v=RoQHiEwVPsQ"  # URL видео
MAX_COUNT = 0  # 0 = все комментарии
PROXY_ADDR = "http://user:pass@ip:port"  # Прокси (опционально)
COOKIE_PATH = "cookies.txt"  # Файл cookies (опционально)
```

2. Запустите:

```bash
python yt_parser_no_api.py
```

## Cookies

Для обхода ошибки "Sign in to confirm you're not a bot":

1. Установите расширение браузера [Get cookies.txt](https://chrome.google.com/webstore/detail/get-cookiestxt-local/incpcelidobhjgjpokccgoncksknigb)
2. Перейдите на youtube.com и экспортируйте cookies
3. Сохраните файл как `cookies.txt` рядом со скриптом

## Прокси

Укажите прокси в формате: `http://user:password@ip:port`

## Вывод

Результат сохраняется в CSV файл вида `comments_{video_id}_{time}.csv`