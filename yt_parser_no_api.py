import csv
import os
import re
import sys
from datetime import datetime, timedelta

try:
    import yt_dlp
except ImportError:
    print("\n[!] КРИТИЧЕСКАЯ ОШИБКА: Библиотека 'yt-dlp' не установлена.")
    print("[*] Пожалуйста, выполните команду: pip install yt-dlp")
    sys.exit(1)

def extract_video_id(url):
    """Извлекает ID видео из ссылки YouTube."""
    pattern = r'(?:v=|\/|be\/|shorts\/)([0-9A-Za-z_-]{11})'
    match = re.search(pattern, url)
    return match.group(1) if match else None

def download_comments_to_csv(url, max_comments=100, proxy=None, cookie_file=None):
    """
    Скачивает комментарии без использования API ключа через yt-dlp 
    и сохраняет их в CSV файл.
    """
    video_id = extract_video_id(url)
    if not video_id:
        print("Ошибка: Неверная ссылка на видео.")
        return

    # Создаем имя файла с временной меткой, чтобы избежать конфликтов (например, если файл открыт в Excel)
    timestamp_str = datetime.now().strftime("%H%M")
    output_file = f"comments_{video_id}_{timestamp_str}.csv"
    
    # Настройки yt-dlp
    ydl_opts = {
        'getcomments': True,
        'skip_download': True,
        'quiet': True,
        'socket_timeout': 60,
        'retries': 5,
        'nocheckcertificate': True,
        'ignoreerrors': True,  # Пропускать ошибки отдельных форматов
        'cookiefile': None,
        'proxy': None
    }
    
    # Находим абсолютный путь к файлу куков, если он указан
    if cookie_file:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        abs_cookie_path = os.path.join(script_dir, cookie_file) if not os.path.isabs(cookie_file) else cookie_file
        
        if os.path.exists(abs_cookie_path):
            print(f"[*] Файл куков найден: {abs_cookie_path}")
            ydl_opts['cookiefile'] = abs_cookie_path
        else:
            print(f"[!] ОШИБКА: Файл куков не найден по пути: {abs_cookie_path}")
            print("[*] Попытка анонимного доступа (может возникнуть ошибка бота).")
    else:
        print("[!] ПРЕДУПРЕЖДЕНИЕ: Файл куков не указан. Попытка анонимного доступа.")

    # Добавляем прокси
    if proxy:
        print(f"[*] Использую прокси: {proxy.split('@')[-1]}") # Печатаем только IP для безопасности
        ydl_opts['proxy'] = proxy

    print(f"Начинаю сбор комментариев для: {url}...")
    print("Это может занять некоторое время (зависит от количества комментариев)...")

    comments_data = []
    
    print(f"[*] Версия yt-dlp: {yt_dlp.version.__version__}")
    print(f"[*] Инициализация yt-dlp...")
    
    # Расширяем настройки для обхода ошибки Requested format
    ydl_opts.update({
        'format': 'best', 
        'noplaylist': True,
        'youtube_include_dash_manifest': False,
        'youtube_include_hls_manifest': False,
        'allow_unplayable_formats': True,
        'ignore_no_formats_error': True,
        'sleep_interval': 1,      # Задержка между запросами
        'max_sleep_interval': 5,  # Максимальная задержка
    })

    print(f"[*] Начало обработки. Фильтр: за последние 3 месяца.")
    
    three_months_ago = datetime.now() - timedelta(days=90)
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            print(f"[*] Запрос информации о видео (это может занять до 1 минуты)...")
            info = ydl.extract_info(url, download=False)
            
            if info is None:
                print("\n[!] ОШИБКА: Информация о видео не получена.")
                print("[*] Это часто случается, если YouTube заблокировал доступ или куки/прокси не работают.")
                return

            if 'comments' in info and info['comments'] is not None:
                print(f"[*] Обработка комментариев...")
                for c in info['comments']:
                    if max_comments > 0 and len(comments_data) >= max_comments:
                        break
                    
                    # Получаем дату комментария
                    ts = c.get('timestamp')
                    if ts:
                        comment_date = datetime.fromtimestamp(ts)
                        # Фильтр по дате (3 месяца)
                        if comment_date < three_months_ago:
                            continue
                        
                        date_str = comment_date.strftime('%Y-%m-%d %H:%M')
                    else:
                        date_str = c.get('time_text', 'N/A')

                    comments_data.append({
                        'date': date_str,
                        'text': c.get('text', 'N/A')
                    })
            else:
                print("Комментарии не найдены или отключены.")
                return

    except Exception as e:
        print(f"Произошла ошибка при скачивании: {e}")
        return

    # Сохранение в CSV
    if comments_data:
        keys = comments_data[0].keys()
        try:
            with open(output_file, 'w', newline='', encoding='utf-8-sig') as f:
                dict_writer = csv.DictWriter(f, fieldnames=keys)
                dict_writer.writeheader()
                dict_writer.writerows(comments_data)
            print(f"Готово! Собрано {len(comments_data)} комментариев.")
            print(f"Результаты сохранены в файл: {output_file}")
        except PermissionError:
            print(f"\n[!] ОШИБКА: Не удалось сохранить файл '{output_file}'.")
            print("[*] Скорее всего, этот файл открыт в Excel или другом редакторе.")
            print("[*] Пожалуйста, ЗАКРОЙТЕ файл и попробуйте запустить скрипт снова.")
        except Exception as e:
            print(f"Ошибка при сохранении CSV: {e}")
    else:
        print("Не удалось собрать комментарии.")

if __name__ == "__main__":
    # --- НАСТРОЙКИ ---
    VIDEO_URL = "https://www.youtube.com/watch?v=RoQHiEwVPsQ" 
    MAX_COUNT = 0 # 0 означает "все комментарии"
    
    # Ваши данные прокси
    PROXY_ADDR = "http://dWAEbp:vNMLSP@134.195.154.145:9558" 

    # Если ошибка "Sign in to confirm you're not a bot", 
    # укажите путь к файлу с куками (txt), экспортированному через расширение браузера (например, "Get cookies.txt")
    # Пример: COOKIE_PATH = "youtube.com_cookies.txt"
    COOKIE_PATH = "cookies.txt" 
    # -----------------

    download_comments_to_csv(VIDEO_URL, MAX_COUNT, PROXY_ADDR, COOKIE_PATH)
    
    print("\n" + "="*30)
    input("Сбор завершен. Нажмите Enter, чтобы закрыть это окно...")
