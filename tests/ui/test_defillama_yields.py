

import re
from playwright.sync_api import Page, expect


def test_defillama_yields_page_loads(page: Page) -> None:
    # Открываем раздел доходностей DefiLlama и ждём готовности DOM-дерева
    page.goto("https://defillama.com/yields", wait_until="domcontentloaded")

    # Проверяем, что заголовок вкладки относится к DefiLlama или Yields (без учёта регистра)
    expect(page).to_have_title(re.compile(r"DefiLlama|Yield", re.IGNORECASE))

    # Проверяем видимость основного блока и наличие ключевых слов TVL или APY
    main_content = page.locator("main")
    expect(main_content).to_be_visible()
    expect(main_content).to_contain_text(re.compile(r"TVL|APY", re.IGNORECASE))