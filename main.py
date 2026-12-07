from src.client import fetch_defi_pools
from src.filter import filter_and_sort_pools, get_top_pools
from src.notifier import build_pools_telegram_text, send_telegram_message

# === НАСТРОЙКИ ПО УМОЛЧАНИЮ ===
ALL_TARGET_CHAINS: list[str] = [
    "Base",
    "Arbitrum",
    "Avalanche",
    "Sui",
    "Ethereum",
    "Solana",
]
TARGET_CHAINS: list[str] = ["Arbitrum", "Solana"]
TARGET_SYMBOLS: list[str] = ["USDC"]

MIN_TVL: float = 2_000_000.0
MIN_VOLUME_RATIO: float = 0.70  # 70% от TVL за 1 день
VOLUME_MODE: str = "pct_tvl"  # "pct_tvl", "gte_tvl" или "min_vol"
MIN_VOLUME_1D: float = 2_000_000.0
MIN_APY: float = 0.0
TOP_COUNT: int = 3
LIMIT_OUTPUT: int | None = None


def resolve_chains_input(raw_value: str, fallback: list[str]) -> list[str]:
    """
    Обрабатывает ввод сети:
- "all" или "все" -> возвращает базовый список из 6 сетей (ALL_TARGET_CHAINS)
- пустая строка -> возвращает значение по умолчанию (fallback)
- иначе -> разбивает ввод по запятой на список сетей
    """
    cleaned = raw_value.strip()
    if not cleaned:
        return fallback

    if cleaned.lower() in {"all", "все", "всё"}:
        return list(ALL_TARGET_CHAINS)

    return [item.strip() for item in cleaned.split(",") if item.strip()]


def parse_symbols_input(raw_value: str, fallback: list[str]) -> list[str]:
    """Превращает строку с токеном/парой в список ['USDC'] или ['ETH-USDC']."""
    cleaned = raw_value.strip()
    if not cleaned:
        return fallback
    return [item.strip() for item in cleaned.split(",") if item.strip()]


def ask_filters_interactively() -> tuple[list[str], list[str]]:
    """Спрашивает сеть (или 'all' / 'все') и токен/пару."""
    print("\n--- Поиск пулов (Enter — по умолчанию; 'all' или 'все' — основные 6 сетей) ---")
    chains_raw = input("Введи сеть (или 'all' / 'все'): ")
    symbols_raw = input("Введи токен или пару: ")

    chains = resolve_chains_input(chains_raw, TARGET_CHAINS)
    symbols = parse_symbols_input(symbols_raw, TARGET_SYMBOLS)
    return chains, symbols


def ask_show_top_pools(total_count: int, top_n: int) -> bool:
    """Спрашивает пользователя, вывести ли ТОП-N пулов по APY, если пулов больше top_n."""
    answer = (
        input(
            f"\nНайдено {total_count} пулов (больше {top_n}). "
            f"Вывести ТОП-{top_n} по APY? (д/да/y — да, Enter/н — нет): "
        )
        .strip()
        .lower()
    )
    return answer in {"д", "да", "y", "yes", "1", "true"}


def format_pool_line(index: int, pool: dict) -> str:
    """Формирует строку с APY, TVL, Volume (24h), Vol/TVL и меткой относительно TVL."""
    project = pool.get("project", "unknown")
    chain = pool.get("chain", "unknown")
    symbol = pool.get("symbol", "unknown")
    apy = float(pool.get("apy") or 0.0)
    tvl = float(pool.get("tvlUsd") or 0.0)
    vol_1d = float(pool.get("volumeUsd1d") or 0.0)

    ratio = (vol_1d / tvl) if tvl > 0 else 0.0
    vol_vs_tvl_tag = ">=TVL" if vol_1d >= tvl else "<TVL"

    return (
        f"{index:>3}. [{chain}] {project} | Пара: {symbol} | "
        f"APY: {apy:.2f}% | TVL: ${tvl:,.0f} | "
        f"Vol (24h): ${vol_1d:,.0f} | Vol/TVL: {ratio:.2f}x ({vol_vs_tvl_tag})"
    )


def main(interactive: bool = True) -> None:
    """Точка входа в MVP DeFi Yield Tracker."""
    if interactive:
        chains, symbols = ask_filters_interactively()
    else:
        chains, symbols = TARGET_CHAINS, TARGET_SYMBOLS

    print("\nЗагружаем пулы с DefiLlama...")
    raw_pools = fetch_defi_pools()

    if not raw_pools:
        print("Не удалось получить список пулов. Проверь подключение к сети.")
        return

    if VOLUME_MODE == "pct_tvl":
        vol_rule_text = f"Vol (24h) >= {MIN_VOLUME_RATIO * 100:.0f}% TVL"
    elif VOLUME_MODE == "gte_tvl":
        vol_rule_text = "Vol (24h) >= TVL"
    else:
        vol_rule_text = f"Vol (24h) >= ${MIN_VOLUME_1D:,.0f}"

    print(
        f"Получено пулов: {len(raw_pools)}. "
        f"Фильтры -> сети={chains}, токен/пара={symbols}, "
        f"min_tvl=${MIN_TVL:,.0f}, правило объёма: {vol_rule_text}, приоритет: APY"
    )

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

    if not matched_pools:
        print("Подходящих пулов по заданным критериям не найдено.")
        return

    pools_to_show = matched_pools if LIMIT_OUTPUT is None else matched_pools[:LIMIT_OUTPUT]
    print(f"\nНайдено пулов: {len(matched_pools)} (выводим: {len(pools_to_show)}):\n")

    for idx, pool in enumerate(pools_to_show, start=1):
        print(format_pool_line(idx, pool))

    telegram_text = build_pools_telegram_text(
        pools=pools_to_show,
        line_formatter=format_pool_line,
        total_found=len(matched_pools),
        max_items=10,
    )
    try:
        send_telegram_message(telegram_text)
        print("\nПодборка пулов отправлена в Telegram!")
    except Exception as exc:
        print(f"\nНе удалось отправить сообщение в Telegram: {exc}")

    if len(matched_pools) > TOP_COUNT:
        if interactive and ask_show_top_pools(len(matched_pools), TOP_COUNT):
            top_pools = get_top_pools(matched_pools, top_n=TOP_COUNT)
            print(f"\n=== ТОП-{len(top_pools)} пула по APY ===\n")
            for idx, pool in enumerate(top_pools, start=1):
                print(format_pool_line(idx, pool))


if __name__ == "__main__":
    main(interactive=True)