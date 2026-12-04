import pytest
from src.filter import get_top_pools, filter_and_sort_pools

@pytest.fixture
def base_apy_pools():
    return [
        {
            "chain": "Base",
            "symbol": "ETH-USDC",
            "tvlUsd": 3_000_000,
            "volumeUsd1d": 4_000_000,
            "apy": 5.0,  
        },
        {
            "chain": "Base",
            "symbol": "WETH-USDC",
            "tvlUsd": 3_000_000,
            "volumeUsd1d": 4_000_000,
            "apy": 25.0, 
        },
        {
            "chain": "Base",
            "symbol": "WETH-cbBTC",
            "tvlUsd": 3_000_000,
            "volumeUsd1d": 4_000_000, 
            "apy": 20.0,  
        }
    ]

def test_get_top_pools_returns_top_n():
    pools = [
        {"symbol": "ETH-USDC", "apy": 25.0},
        {"symbol": "SOL-USDC", "apy": 18.0},
        {"symbol": "WBTC-ETH", "apy": 12.0},
        {"symbol": "SUI-USDC", "apy": 8.0},
    ]

    top_three = get_top_pools(pools, top_n=3)

    assert len(top_three) == 3
    assert top_three[0]["symbol"] == "ETH-USDC"
    assert top_three[1]["symbol"] == "SOL-USDC"
    assert top_three[2]["symbol"] == "WBTC-ETH"

def test_filter_and_sort_pools_basic():
    pools = [
        {
            "chain": "Base",
            "symbol": "ETH-USDC",
            "tvlUsd": 5_000_000,
            "volumeUsd1d": 4_000_000,  # 80% от TVL — подходит
            "apy": 35.0,
        },
        {
            "chain": "Arbitrum",
            "symbol": "WBTC-ETH",
            "tvlUsd": 3_000_000,
            "volumeUsd1d": 2_500_000,  # ~83% от TVL — подходит и APY выше
            "apy": 25.0,
        },
        {
            "chain": "Base",
            "symbol": "LOW-VOL",
            "tvlUsd": 4_000_000,
            "volumeUsd1d": 1_000_000,  # 25.5% от TVL — должно отсеяться
            "apy": 50.0,
        }
    ]

    result = filter_and_sort_pools(
        pools=pools,
        chains=["Base", "Arbitrum"],
        symbols=["ETH", "USDC"],
        min_tvl=2_000_000,
        min_volume_ratio=0.70,
        volume_mode="pct_tvl",
    )


    assert len(result) == 2
    assert result[0]["symbol"] == "ETH-USDC"
    assert result[1]["symbol"] == "WBTC-ETH"



def test_filter_and_sort_pools_with_min_tvlusd():
    """Тестируем фильтрацию и сортировку пулов по минимальному TVL"""

    pools = [
         {
            "chain": "Base",
            "symbol": "ETH-USDC",
            "tvlUsd": 5_000_000,     # TVL пула выше минимального
               "volumeUsd1d": 4_000_000,
               "apy": 35.0,
         },
         {
            "chain": "Base",
            "symbol": "WETH-USDC",
            "tvlUsd": 2_000_000,     # граница минимального TVL
            "volumeUsd1d": 4_000_000,
            "apy": 35.0,
        },
        {
            "chain": "Base",
            "symbol": "WETH-cbBTC",
            "tvlUsd": 1_999_999,     # TVL пула ниже минимального на 1 (отсеется)
            "volumeUsd1d": 4_000_000,
            "apy": 35.0,
        },
        {
            "chain": "Base",
            "symbol": "ETH-WETH",
            "tvlUsd": 1_000_000,     # TVL пула ниже минимального (отсеется)
            "volumeUsd1d": 4_000_000,
            "apy": 35.0,
        }
    ] 

    result = filter_and_sort_pools(
        pools=pools,
        min_tvl=2_000_000)

    assert len(result) == 2
    assert result[0]["symbol"] == "ETH-USDC"
    assert result[1]["symbol"] == "WETH-USDC"



@pytest.mark.parametrize(
    "min_apy, count_expected", [
        (0.0, 3),
        (10.0, 2),
        (20.0, 2),
        (30.0, 0),
    ]
)
def test_pools_apy_count (base_apy_pools, min_apy, count_expected):
    """Тестируем выдачу каждой пары по apy и числу выдачи""" 
    result = filter_and_sort_pools(
        pools=base_apy_pools,
        min_apy= min_apy) #APY самый маленький должен быть в самом верху списка

    assert len(result) == count_expected


def test_filter_and_sort_pools_apy_filtering(base_apy_pools):
    """Тестируем фильтрацию и сортировку пулов по APY +  Фикстура""" 
    result = filter_and_sort_pools(
        pools=base_apy_pools,
        min_apy= float(0.0)) #APY самый маленький должен быть в самом верху списка

    assert len(result) == 3
    assert result[0]["symbol"] == "WETH-USDC"
    assert result[1]["symbol"] == "WETH-cbBTC"
    assert result[2]["symbol"] == "ETH-USDC"

   
