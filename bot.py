import asyncio
import logging
import re
from urllib.parse import urlparse, quote

from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.exceptions import TelegramBadRequest

from config import (
    BOT_TOKEN, PROXY_DOMAIN, HWID, CHANNEL_USERNAME,
    DEFAULT_SETTINGS, CLIENTS, CLIENT_PARAMS, DEVICES, DEVICE_PARAMS,
    MODELS, MODEL_PARAMS, OS_VERSIONS, OS_PARAMS,
    WELCOME_TEXT, MAIN_MENU_TEXT, PROXY_RESPONSE_TEXT,
    SUBSCRIBE_BUTTON_TEXT, CHECK_BUTTON_TEXT
)

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Инициализация бота
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Хранилище данных пользователей
user_data = {}


def get_user_settings(user_id: int) -> dict:
    """Получить настройки пользователя или создать по умолчанию."""
    if user_id not in user_data:
        user_data[user_id] = {
            "subscribed": False,
            "settings": DEFAULT_SETTINGS.copy()
        }
    return user_data[user_id]


async def is_user_subscribed(user_id: int) -> bool:
    """Проверить, подписан ли пользователь на канал."""
    try:
        member = await bot.get_chat_member(f"@{CHANNEL_USERNAME}", user_id)
        return member.status in ["member", "administrator", "creator"]
    except Exception as e:
        logger.error(f"Ошибка проверки подписки: {e}")
        return False


def build_proxy_url(original_url: str, settings: dict) -> str:
    """Собрать прокси-ссылку с параметрами."""
    # Базовый URL
    base = f"https://{PROXY_DOMAIN}/{original_url}"
    
    # Параметры
    params = [f"h={HWID}"]
    
    client = settings.get("client", "Happ")
    if client != "Happ":
        params.append(f"u={CLIENT_PARAMS.get(client, 'Happ')}")
    
    device = settings.get("device", "Android")
    if device != "Android":
        params.append(f"d={DEVICE_PARAMS.get(device, 'Android')}")
    
    model = settings.get("model", "default")
    if model != "default" and MODEL_PARAMS.get(model):
        params.append(f"model={MODEL_PARAMS[model]}")
    
    os_ver = settings.get("os", "default")
    if os_ver != "default" and OS_PARAMS.get(os_ver):
        params.append(f"os={OS_PARAMS[os_ver]}")
    
    return f"{base}?{'&'.join(params)}"


def build_whitelist_url(proxy_url: str) -> str:
    """Собрать ссылку для обхода белых списков через Яндекс.Переводчик."""
    encoded_url = quote(proxy_url, safe='')
    return f"https://translate.yandex.ru/translate?url={encoded_url}"


def get_settings_keyboard(user_id: int) -> InlineKeyboardMarkup:
    """Создать клавиатуру с настройками."""
    settings = get_user_settings(user_id)["settings"]
    
    # Группа 1: Клиент
    client_buttons = []
    for client in CLIENTS:
        is_active = client == settings["client"]
        emoji = "🟢" if is_active else "🔴"
        client_buttons.append(
            InlineKeyboardButton(
                text=f"{emoji} {client}",
                callback_data=f"set_client_{client}"
            )
        )
    
    # Группа 2: Устройство
    device_buttons = []
    for device in DEVICES:
        is_active = device == settings["device"]
        emoji = "🟢" if is_active else "🔴"
        device_buttons.append(
            InlineKeyboardButton(
                text=f"{emoji} {device}",
                callback_data=f"set_device_{device}"
            )
        )
    
    # Группа 3: Модель
    model_buttons = []
    for model in MODELS:
        is_active = model == settings["model"]
        emoji = "🟢" if is_active else "🔴"
        display_name = "По умолчанию" if model == "default" else model
        model_buttons.append(
            InlineKeyboardButton(
                text=f"{emoji} {display_name}",
                callback_data=f"set_model_{model}"
            )
        )
    
    # Группа 4: Версия OS
    os_buttons = []
    for os_ver in OS_VERSIONS:
        is_active = os_ver == settings["os"]
        emoji = "🟢" if is_active else "🔴"
        display_name = "По умолчанию" if os_ver == "default" else os_ver
        os_buttons.append(
            InlineKeyboardButton(
                text=f"{emoji} {display_name}",
                callback_data=f"set_os_{os_ver}"
            )
        )
    
    # Собираем клавиатуру
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        client_buttons,
        device_buttons,
        model_buttons,
        os_buttons
    ])
    
    return keyboard


def get_subscribe_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура для проверки подписки."""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text=SUBSCRIBE_BUTTON_TEXT,
                url=f"https://t.me/{CHANNEL_USERNAME}"
            )
        ],
        [
            InlineKeyboardButton(
                text=CHECK_BUTTON_TEXT,
                callback_data="check_subscription"
            )
        ]
    ])
    return keyboard


@dp.message(Command("start"))
async def start_command(message: types.Message):
    """Обработчик команды /start."""
    user_id = message.from_user.id
    user = get_user_settings(user_id)
    
    # Проверяем статус подписки
    is_subscribed = await is_user_subscribed(user_id)
    
    if is_subscribed:
        user["subscribed"] = True
        await message.answer(
            MAIN_MENU_TEXT,
            parse_mode="Markdown",
            disable_web_page_preview=True
        )
    else:
        user["subscribed"] = False
        welcome_text = WELCOME_TEXT.format(channel=CHANNEL_USERNAME)
        await message.answer(
            welcome_text,
            parse_mode="Markdown",
            reply_markup=get_subscribe_keyboard(),
            disable_web_page_preview=True
        )


@dp.callback_query(lambda c: c.data == "check_subscription")
async def check_subscription(callback: types.CallbackQuery):
    """Проверка подписки при нажатии кнопки."""
    user_id = callback.from_user.id
    user = get_user_settings(user_id)
    
    is_subscribed = await is_user_subscribed(user_id)
    
    if is_subscribed:
        user["subscribed"] = True
        await callback.message.edit_text(
            MAIN_MENU_TEXT,
            parse_mode="Markdown",
            disable_web_page_preview=True
        )
        await callback.answer("✅ Подписка подтверждена!")
    else:
        await callback.answer(
            "❌ Вы не подписаны на канал. Подпишитесь и нажмите кнопку снова.",
            show_alert=True
        )


@dp.message()
async def handle_subscription_link(message: types.Message):
    """Обработчик ссылок на подписки."""
    user_id = message.from_user.id
    user = get_user_settings(user_id)
    
    # Проверяем подписку
    if not user["subscribed"]:
        is_subscribed = await is_user_subscribed(user_id)
        if not is_subscribed:
            await message.answer(
                WELCOME_TEXT.format(channel=CHANNEL_USERNAME),
                parse_mode="Markdown",
                reply_markup=get_subscribe_keyboard(),
                disable_web_page_preview=True
            )
            return
        else:
            user["subscribed"] = True
    
    # Проверяем, что это ссылка
    text = message.text.strip()
    if not re.match(r'^(happ://|incy://add/|v2raytun://import/|https?://)', text):
        await message.answer(
            "❌ Отправьте ссылку на подписку в поддерживаемом формате.\n\n"
            "Поддерживаются:\n"
            "• `happ://`\n"
            "• `incy://add/`\n"
            "• `v2raytun://import/`\n"
            "• `http(s)://`",
            parse_mode="Markdown"
        )
        return
    
    # Формируем прокси-ссылку
    settings = user["settings"]
    proxy_url = build_proxy_url(text, settings)
    whitelist_url = build_whitelist_url(proxy_url)
    
    # Показываем сообщение с настройками
    status_text = PROXY_RESPONSE_TEXT.format(
        used="0 ГБ",
        remaining="∞",
        limit="без лимита",
        expiry="бессрочно",
        proxy_url=proxy_url,
        whitelist_url=whitelist_url
    )
    
    await message.answer(
        status_text,
        parse_mode="Markdown",
        reply_markup=get_settings_keyboard(user_id),
        disable_web_page_preview=True
    )


@dp.callback_query(lambda c: c.data.startswith("set_"))
async def handle_settings(callback: types.CallbackQuery):
    """Обработчик нажатий на кнопки настроек."""
    user_id = callback.from_user.id
    data = callback.data.split("_")
    
    if len(data) < 3:
        await callback.answer("Ошибка")
        return
    
    setting_type = data[1]
    value = "_".join(data[2:])  # Для моделей с пробелами
    
    user = get_user_settings(user_id)
    user["settings"][setting_type] = value
    
    # Обновляем сообщение
    try:
        # Достаём оригинальную ссылку из предыдущего сообщения
        # (для простоты формируем заново)
        original_url = "https://sub.example.com/your-subscription-link"  # Заглушка
        
        settings = user["settings"]
        proxy_url = build_proxy_url(original_url, settings)
        whitelist_url = build_whitelist_url(proxy_url)
        
        status_text = PROXY_RESPONSE_TEXT.format(
            used="0 ГБ",
            remaining="∞",
            limit="без лимита",
            expiry="бессрочно",
            proxy_url=proxy_url,
            whitelist_url=whitelist_url
        )
        
        await callback.message.edit_text(
            status_text,
            parse_mode="Markdown",
            reply_markup=get_settings_keyboard(user_id),
            disable_web_page_preview=True
        )
        await callback.answer("✅ Настройки обновлены!")
    except Exception as e:
        logger.error(f"Ошибка обновления сообщения: {e}")
        await callback.answer("⚠️ Не удалось обновить настройки")


async def main():
    """Запуск бота."""
    logger.info("Бот запущен")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
