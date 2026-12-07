import os
import time
import requests
from dotenv import load_dotenv

from main import (
    MIN_APY,
    MIN_TVL,
    MIN_VOLUME_1D,
    MIN_VOLUME_RATIO,
    TARGET_CHAINS,
    TARGET_SYMBOLS,
    VOLUME_MODE,
    parse_symbols_input,
    resolve_chains_input,
)
from src.client import fetch_defi_pools
from src.filter import filter_and_sort_pools
from src.notifier import build_pools_telegram_text

load_dotenv()

POLL_TIMEOUT = 10
DEFAULT_ALIASES = {"-", "default", "дефолт", "по умолчанию"}

# Храним состояние диалога по chat_id:
# {"step": "waiting_chains" | "waiting_symbols", "chains": [...]}
user_states: dict[int, dict] = {}


def get_bot_config() -> tuple[str, str]:
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    allowed_chat_id = os.getenv("TELEGRAM_CHAT_ID")
    if not token or not allowed_chat_id:
        raise ValueError("Не заданы TELEGRAM_BOT_TOKEN или TELEGRAM_CHAT_ID в .env")
    return token, str(allowed_chat_id)


def tg_request(token: str, method: str, params: dict | None = None, json_data: dict | None = None) -> dict:
    url = f"https://api.telegram.org/bot{token}/{method}"
    resp = requests.post(url, params=params, json=json_data, timeout=POLL_TIMEOUT + 10)
    resp.raise_for_status()
    return resp.json()


def send_reply(token: str, chat_id: int, text: str) -> None:
    tg_request(token, "sendMessage", json_data={"chat_id": chat_id, "text": text})


def normalize_filter_input(raw_text: str) -> str:
    cleaned = raw_text.strip()
    if cleaned.lower() in DEFAULT_ALIASES:
        return ""
    return cleaned


def run_search_and_send(token: str, chat_id: int, chains: list[str], symbols: list[str]) -> None:
    send_reply(
        token,
        chat_id,
        f"⏳ Ищу пулы...\nСети: {', '.join(chains)}\nТокен/пара: {', '.join(symbols)}",
    )

    raw_pools = fetch_defi_pools()
    if not raw_pools:
        send_reply(token, chat_id, "❌ Не удалось получить пулы с DefiLlama. Попробуй позже.")
        return

    matched_pools = filter_and_sort_pools(
        pools=raw_pools,
        chains=chains,
        symbols=symbols,
        min_tvl=MIN_TVL,
        min_volume_ratio=MIN_VOLUME_RATIO,
        volume_mode=VOLUME_MODE,
        min_volume_1d=MIN_VOLUME_1D,
        min_apy=MIN_APY,
    )

    message = build_pools_telegram_text(
        pools=matched_pools,
        total_found=len(matched_pools),
        max_items=10,
    )
    send_reply(token, chat_id, message)


def handle_text_message(token: str, chat_id: int, text: str) -> None:
    cleaned = text.strip()
    lowered = cleaned.lower()

    if lowered in {"/cancel", "отмена"}:
        user_states.pop(chat_id, None)
        send_reply(token, chat_id, "Диалог сброшен. Напиши /start или /pools, чтобы начать заново.")
        return

    if lowered.startswith("/start") or lowered.startswith("/pools"):
        user_states[chat_id] = {"step": "waiting_chains"}
        default_chains_str = ", ".join(TARGET_CHAINS)
        send_reply(
            token,
            chat_id,
            "👴 Привет! Начинаем подбор пулов.\n\n"
            "1️⃣ Введи сеть или список через запятую (например: Arbitrum, Base)\n"
            "• `all` или `все` — основные 6 сетей\n"
            f"• `-` — по умолчанию ({default_chains_str})\n"
            "• `/cancel` — отмена",
        )
        return

    state = user_states.get(chat_id)
    if not state:
        send_reply(token, chat_id, "Напиши /start или /pools, чтобы запустить поиск пулов.")
        return

    if state["step"] == "waiting_chains":
        normalized_chains = normalize_filter_input(cleaned)
        chains = resolve_chains_input(normalized_chains, TARGET_CHAINS)
        state["chains"] = chains
        state["step"] = "waiting_symbols"

        default_symbols_str = ", ".join(TARGET_SYMBOLS)
        send_reply(
            token,
            chat_id,
            f"Принято сети: {', '.join(chains)}.\n\n"
            "2️⃣ Теперь введи токен или пару (например: USDC или ETH-USDC)\n"
            f"• `-` — по умолчанию ({default_symbols_str})",
        )
        return

    if state["step"] == "waiting_symbols":
        normalized_symbols = normalize_filter_input(cleaned)
        symbols = parse_symbols_input(normalized_symbols, TARGET_SYMBOLS)
        chains = state.get("chains", TARGET_CHAINS)

        # Очищаем состояние после завершения диалога
        user_states.pop(chat_id, None)
        run_search_and_send(token, chat_id, chains, symbols)


def poll_updates() -> None:
    token, allowed_chat_id = get_bot_config()
    offset: int | None = None

    print("🤖 CryptoDED слушает Telegram... Нажми Ctrl+C для остановки.")
    while True:
        try:
            params = {"timeout": POLL_TIMEOUT}
            if offset is not None:
                params["offset"] = offset

            data = tg_request(token, "getUpdates", params=params)
            if not data.get("ok"):
                time.sleep(2)
                continue

            for update in data.get("result", []):
                offset = update["update_id"] + 1
                message = update.get("message")
                if not message:
                    continue

                chat_id = message["chat"]["id"]
                # Безопасность: реагируем только на твой личный TELEGRAM_CHAT_ID
                if str(chat_id) != allowed_chat_id:
                    continue

                text = message.get("text")
                if text:
                    handle_text_message(token, chat_id, text)

        except KeyboardInterrupt:
            print("\nОстановлено пользователем.")
            break
        except requests.exceptions.RequestException:
            # Временный разрыв соединения с Telegram — тихо переподключаемся
            time.sleep(2)
        except Exception as exc:
            print(f"[Ошибка polling]: {exc}")
            time.sleep(3)


if __name__ == "__main__":
    poll_updates()