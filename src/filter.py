def filter_and_sort_pools(
    pools: list[dict],
    chains: list[str] | None = None,
    symbols: list[str] | None = None,
    min_tvl: float = 2_000_000.0,
    min_volume_ratio: float = 0.70,
    volume_mode: str = "pct_tvl",
    min_volume_1d: float = 1_000_000.0,
    min_apy: float = 0.0,
) -> list[dict]:
    """
    Фильтрует пулы по сетям, токенам/парам, минимальному TVL (по умолчанию $2,000,000)
    и суточному объёму за 1 день (volumeUsd1d):
    - "pct_tvl": Vol (24h) >= min_volume_ratio * TVL (по умолчанию >= 70% от TVL)
    - "gte_tvl": Vol (24h) >= TVL
    - "min_vol": Vol (24h) >= min_volume_1d
    Сортирует результат по убыванию APY (при равном APY — по убыванию TVL).
    """
    if not pools:
        return []

    normalized_chains = {c.strip().lower() for c in chains if c.strip()} if chains else None
    normalized_symbols = [s.strip().lower() for s in symbols if s.strip()] if symbols else None

    filtered_pools: list[dict] = []

    for pool in pools:
        if not isinstance(pool, dict):
            continue

        # 1. Фильтр по сети
        pool_chain = str(pool.get("chain") or "").strip().lower()
        if normalized_chains is not None and pool_chain not in normalized_chains:
            continue

        # 2. Фильтр по токену / паре
        # Если ввели пару вроде "ETH/USDC" или "ETH USDC", нормализуем разделители
        pool_symbol = str(pool.get("symbol") or "").strip().lower()
        if normalized_symbols is not None:
            matched_symbol = False
            for sym in normalized_symbols:
                clean_sym = sym.replace("/", "-").replace(" ", "-")
                if clean_sym in pool_symbol or sym in pool_symbol:
                    matched_symbol = True
                    break
            if not matched_symbol:
                continue

        # 3. Базовый фильтр по минимальному TVL
        raw_tvl = pool.get("tvlUsd")
        tvl = float(raw_tvl) if raw_tvl is not None else 0.0
        if tvl < min_tvl:
            continue

        # 4. Фильтр по объёму за 1 день (volumeUsd1d)
        raw_vol_1d = pool.get("volumeUsd1d")
        vol_1d = float(raw_vol_1d) if raw_vol_1d is not None else 0.0

        if volume_mode == "pct_tvl":
            if vol_1d < tvl * min_volume_ratio:
                continue
        elif volume_mode == "gte_tvl":
            if vol_1d < tvl:
                continue
        else:
            if vol_1d < min_volume_1d:
                continue

        # 5. Опциональный мягкий порог по APY (0.0 — не отсекает пулы)
        raw_apy = pool.get("apy")
        apy = float(raw_apy) if raw_apy is not None else 0.0
        if apy < min_apy:
            continue

        filtered_pools.append(pool)

    return sorted(
        filtered_pools,
        key=lambda item: (
            float(item.get("apy") or 0.0),
            float(item.get("tvlUsd") or 0.0),
        ),
        reverse=True,
    )


def get_top_pools(pools: list[dict], top_n: int = 3) -> list[dict]:
    """
    Возвращает top_n лучших пулов из уже отсортированного списка.
    Если пулов меньше top_n — возвращает все доступные без ошибки.
    """
    if not pools or top_n <= 0:
        return []
    return pools[:top_n]