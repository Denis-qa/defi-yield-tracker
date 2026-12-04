import requests

# Открытый эндпоинт DefiLlama со списком всех пулов доходности
DEFILLAMA_POOLS_URL = "https://yields.llama.fi/pools"


def fetch_defi_pools(url: str = DEFILLAMA_POOLS_URL, timeout: int = 10) -> list[dict]:
    """
    Выполняет GET-запрос к DefiLlama API и возвращает список пулов ликвидности.
    При ошибке сети или некорректном ответе возвращает пустой список.
    """
    try:
        # Ограничиваем время ожидания ответа (timeout), чтобы скрипт не завис навечно
        response = requests.get(url, timeout=timeout)

        # Если HTTP-статус не успешный (например, 404 или 500) — выбрасываем исключение
        response.raise_for_status()

        # Преобразуем текст ответа в словарь Python из JSON
        payload = response.json()

        # В ответе DefiLlama список пулов лежит под ключом "data"
        pools = payload.get("data", [])
        return pools if isinstance(pools, list) else []

    except requests.exceptions.RequestException as error:
        print(f"[Ошибка сети при запросе к DefiLlama]: {error}")
        return []
    except ValueError as error:
        print(f"[Ошибка разбора JSON от DefiLlama]: {error}")
        return []