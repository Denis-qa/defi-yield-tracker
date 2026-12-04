# DeFi Yield Tracker

Инструмент на Python для получения, фильтрации и анализа DeFi-пулов доходности с открытых данных DefiLlama, дополненный автотестами (API и UI smoke на Playwright + pytest).

## Структура проекта

- `main.py` — точка входа и основной сценарий запуска трекера.
- `src/` — основная логика проекта:
  - `client.py` — получение данных о пулах через API.
  - `filter.py` — фильтрация и сортировка пулов по заданным критериям.
- `tests/` — автотесты:
  - `api/` — тесты клиентской логики и фильтрации (`test_client.py`, `test_filter.py`).
  - `ui/` — smoke UI-тест раздела доходностей DefiLlama (`test_defillama_yields.py`).
- `requirements.txt` — зависимости Python для работы проекта и тестов.

## Установка и запуск

Создай и активируй виртуальное окружение:
   ```bash
   python -m venv .venv
   # Windows (PowerShell):
   .\.venv\Scripts\Activate.ps1
   # macOS / Linux:
   source .venv/bin/activate

Установи зависимости
   pip install -r requirements.txt

Установи браузеры для Playwright (для запуска UI-тестов)
   playwright install

Запусти основной скрипт
   python main.py

Все тесты
   pytest -v

UI smoke-тест DefiLlama (в видимом окне браузера, чтобы проще проходить антибот-проверки):
   pytest tests/ui/test_defillama_yields.py -v --headed

Планы развития
AI-помощник для оценки пулов и рисков.
Расширение тестового покрытия.

