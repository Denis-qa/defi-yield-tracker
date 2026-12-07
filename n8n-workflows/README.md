# AI-Driven QA Workflows (n8n)

Набір AI-воркфлоу в `n8n` для автоматизації ключових задач QA команди в тестуванні: Shift-Left аудиту вимог і генерації ISTQB тест-планів безпосередньо з Confluence.

## Воркфлоу в репозиторії

### 1. Shift-Left Requirements Analysis (`inbSU44mLKDufzrt-QA_Agent_Workflow_1_Shift_Left_Requirements_Analysis_Gemini_Claude_.json`)
Автоматичний аудит технічних завдань (ТЗ) до старту розробки.
- **Вхідні дані:** URL сторінки Confluence, її назва або сирий текст ТЗ (через чат або Webhook).
- **Логіка роботи:**
  1. Отримує текст специфікації через Confluence REST API (за ID сторінки або CQL-пошуком).
  2. Оцінює обсяг контексту в токенах та обирає модель:
     - `gemini-3-flash-preview` — для великих специфікацій (> 10 000 токенів).
     - `claude-haiku-4-5-20251001` — для компактних вимог.
  3. Формує структурований звіт аудиту за 4 блоками: логічні суперечності, пропущені edge cases, ризики (Security, Performance, UX) та точкові запитання до PM/BA/Dev.

### 2. ISTQB Test Plan Generator (`lkVUzUmsb7wuvhHz-_Sharks_Code_Workflow_2_Test_Plan_Generator.json`)
Генератор стандартизованих тест-планів за ISTQB з автоматичною публікацією в Confluence.
- **Вхідні дані:** URL, назва сторінки Confluence або текст ТЗ із вбудованого чату.
- **Логіка роботи:**
  1. Завантажує ТЗ із Confluence або приймає переданий текст.
  2. Генерує валідний Confluence Storage Format (HTML-таблиці) через `claude-haiku-4-5-20251001` за заданим шаблоном: In/Out of Scope, види тестування (функціональне, інтеграційне, API, UI, Smoke, регресійне), браузери та пристрої, Entry/Exit Criteria, Rollback Plan, ризики, ключові ресурси, оцінка трудозатрат та Jira Scope.
  3. Створює сторінку в цільовому просторі Confluence, повертає посилання в чат і надсилає сповіщення в Telegram.

## Як імпортувати в n8n

1. Відкрийте ваш інстанс `n8n` та створіть новий Workflow.
2. Натисніть **Меню (три крапки) -> Import from File...** та виберіть потрібний `.json`-файл.
3. Налаштуйте облікові дані (**Credentials**) у відповідних вузлах:
   - **Confluence HTTP Basic Auth** (email + API Token Atlassian) та актуальні `spaceId` / `parentId` / домен Confluence.
   - **Anthropic API** та **Google Gemini API**.
   - **Telegram API** (опціонально, для сповіщень про створення тест-плану).
4. Активуйте воркфлоу та протестуйте через Chat Trigger або Webhook.
```

