import os
from dotenv import load_dotenv

load_dotenv()

# === ОБЯЗАТЕЛЬНЫЕ НАСТРОЙКИ ===
BOT_TOKEN = os.getenv("BOT_TOKEN")
PROXY_DOMAIN = os.getenv("PROXY_DOMAIN")
HWID = os.getenv("HWID")
CHANNEL_USERNAME = os.getenv("CHANNEL_USERNAME")

# Проверка обязательных переменных
if not all([BOT_TOKEN, PROXY_DOMAIN, HWID, CHANNEL_USERNAME]):
    raise ValueError("Одна или несколько переменных окружения не заданы! Проверьте .env файл.")

# === НАСТРОЙКИ ПО УМОЛЧАНИЮ ===
DEFAULT_SETTINGS = {
    "client": "Happ",
    "device": "Android",
    "model": "default",
    "os": "default"
}

# === ПАРАМЕТРЫ ДЛЯ КНОПОК ===
# Клиенты
CLIENTS = ["Happ", "v2rayTun", "INCY"]
CLIENT_PARAMS = {
    "Happ": "Happ",
    "v2rayTun": "v2raytun",
    "INCY": "INCY"
}

# Устройства
DEVICES = ["Android", "iOS"]
DEVICE_PARAMS = {
    "Android": "Android",
    "iOS": "iOS"
}

# Модели
MODELS = ["default", "Samsung S25 Ultra", "Pixel"]
MODEL_PARAMS = {
    "default": "",
    "Samsung S25 Ultra": "Samsung%20S25%20Ultra",
    "Pixel": "Pixel"
}

# Версии OS
OS_VERSIONS = ["default", "Android 13", "iOS 17"]
OS_PARAMS = {
    "default": "",
    "Android 13": "13",
    "iOS 17": "17"
}

# === ТЕКСТЫ СООБЩЕНИЙ ===
WELCOME_TEXT = """🔓 *VPN Decryptor Pro*

⚠️ Для использования бота подпишитесь на наш канал:
👉 @{channel}

После подписки нажмите кнопку ниже."""

MAIN_MENU_TEXT = """🔓 *VPN Decryptor Pro*

Отправьте ссылку на подписку для расшифровки.

Поддерживаются:
• `happ://`
• `incy://add/`
• `v2raytun://import/`
• `http(s)://`

📌 Пример: `https://sub.example.com/your-subscription-link`"""

PROXY_RESPONSE_TEXT = """🔓 *VPN Decryptor Pro*

📡 *Статус подписки:*
▪ Использовано: {used}
▪ Осталось: {remaining}
▪ Лимит: {limit}
▪ Действует: {expiry}

🌐 *Прокси-ссылка для клиента:*
`{proxy_url}`

🔗 [Открыть прокси-ссылку в браузере]({proxy_url})

📝 *Для обхода белых списков:*
`{whitelist_url}`

---
• Прокси-ссылка нужна для использования подписки в любом приложении.
• Прокси-ссылка для белых списков продолжает обновлять подписку даже при включении белых списков.
• Прокси-ссылка для белых списков в формате json не работает в happ на мобильных устройствах.
• Если у Вас лимит устройств или приложение не поддерживается, укажите HWID, который закреплён за вашим устройством, на котором работает подписка.
• Открывайте прокси-ссылку в браузере и проверяйте результат."""

SUBSCRIBE_BUTTON_TEXT = "📢 ПОДПИСАТЬСЯ"
CHECK_BUTTON_TEXT = "✅ Я ПОДПИСАЛСЯ"
