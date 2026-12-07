import os
import requests
from dotenv import load_dotenv

load_dotenv()


def format_pool_telegram_card(index: int, pool: dict) -> str:
    """Формирует компактную читаемую карточку пула для Telegram."""
    project = pool.get("project", "unknown")
    chain = pool.get("chain", "unknown")
    symbol = pool.get("symbol", "unknown")
    apy = float(pool.get("apy") or 0.0)
    tvl = float(pool.get("tvlUsd") or 0.0)
    vol_1d = float(pool.get("volumeUsd1d") or 0.0)

    ratio = (vol_1d / tvl) if tvl > 0 else 0.0
    vol_tag = ">=TVL" if vol_1d >= tvl else "<TVL"

    return (
        f"{index}. 🔹 {symbol} • {project} ({chain})\n"
        f"   APY: {apy:.2f}% | TVL: ${tvl:,.0f}\n"
        f"   Vol 24h: ${vol_1d:,.0f} ({ratio:.2f}x, {vol_tag})"
    )


def build_pools_telegram_text(
    pools: list[dict],
    line_formatter=None,
    total_found: int = 0,
    max_items: int = 10,
) -> str:
    """Собирает читаемый текст сообщения для Telegram из списка пулов."""
    if not pools:
        return "👴 Дед не нашел подходящих пулов по заданным критериям 😕."

    shown_pools = pools[:max_items]
    card_formatter = format_pool_telegram_card

    header = (
        f"👴 Лови свой топ пулов от Деда! 🚀\n"
        f"Найдено: {total_found} | В подборке: {len(shown_pools)}\n"
    )
    cards = [card_formatter(idx, pool) for idx, pool in enumerate(shown_pools, start=1)]
    return header + "\n" + "\n\n".join(cards)


def send_telegram_message(text: str) -> bool:
    """Отправляет текстовое сообщение в Telegram через Bot API."""
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")

    if not token or not chat_id:
        raise ValueError("Не заданы TELEGRAM_BOT_TOKEN или TELEGRAM_CHAT_ID в .env")

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
    }

    response = requests.post(url, json=payload, timeout=10)
    response.raise_for_status()
    return True


if __name__ == "__main__":
    send_telegram_message("Привет! Проверка связи от КРИПТО ДЕДА 🚀👴 ")
    print("Сообщение успешно отправлено в Telegram!")