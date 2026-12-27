# Tea Store — Telegram-магазин чая с криптооплатой и React-админкой

Полноценный интернет-магазин чая, работающий через Telegram-бота, с веб-админкой на React.
Готов к разворачиванию на обычном Linux VPS (Docker Compose). Kubernetes не требуется.

## Стек

| Слой | Технологии |
|------|------------|
| Backend | Python 3.12+, FastAPI, SQLAlchemy 2.x (async), PostgreSQL, Alembic, Pydantic, Redis |
| Бот | aiogram 3.x (inline-клавиатуры, FSM) |
| Платежи | Адаптерная архитектура: NOWPayments / Cryptomus / заглушка для разработки (TON, USDT-TON/TRON/POLYGON) |
| Фоновые задачи | APScheduler (снятие просроченных резервов, проверка платежей) |
| Frontend | React 18, TypeScript, Vite, React Router, TanStack Query, Zustand, Axios, Tailwind CSS, shadcn-подобные UI |
| Инфраструктура | Docker, Docker Compose, Nginx, PostgreSQL, Redis |

## Структура проекта

```
tea-store/
├── backend/                # FastAPI + aiogram бот
│   ├── app/
│   │   ├── main.py         # точка входа API
│   │   ├── core/           # конфиг, БД, безопасность (JWT, bcrypt)
│   │   ├── models/         # SQLAlchemy 2.x модели (все сущности из ТЗ)
│   │   ├── schemas/        # Pydantic-схемы
│   │   ├── api/            # REST API (v1) + Swagger (/docs)
│   │   ├── services/       # бизнес-логика (заказы, склад, корзина, платежи, уведомления)
│   │   ├── repositories/   # базовый репозиторий
│   │   ├── bot/            # диспетчер, состояния, клавиатуры, обработчики
│   │   ├── payments/       # базовый интерфейс + адаптеры (NOWPayments, Cryptomus, Manual)
│   │   ├── inventory/      # атомарное резервирование остатков
│   │   ├── orders/         # машина статусов заказов
│   │   └── tasks/          # фоновые задачи
│   ├── migrations/         # Alembic миграции
│   ├── tests/              # pytest-тесты (17 шт.)
│   ├── requirements.txt
│   ├── Dockerfile / Dockerfile.bot
│   ├── seed.py             # наполнение тестовыми данными
│   └── pytest.ini
├── frontend/               # React-админка
│   ├── src/
│   │   ├── api/            # axios-клиент
│   │   ├── components/ui/  # базовые UI-компоненты (shadcn-подобные)
│   │   ├── layouts/        # MainLayout (боковое меню)
│   │   ├── pages/          # Dashboard, Города, Магазины, Категории, Товары, Склад, Заказы, Платежи, Пользователи, Настройки
│   │   ├── stores/         # Zustand (auth)
│   │   └── types/
│   ├── Dockerfile / nginx.conf
│   └── package.json
├── docker/                 # Nginx конфиги
├── scripts/                # backup.sh
├── docker-compose.yml      # backend, bot, frontend, db, redis, nginx
├── .env.example            # шаблон переменных окружения
├── README.md
└── Makefile
```

## Быстрый старт (Linux VPS)

1. Скопируйте окружение и заполните секреты:
   ```bash
   cp .env.example .env
   nano .env   # TELEGRAM_BOT_TOKEN, платежные ключи, пароли
   ```
2. Соберите и запустите:
   ```bash
   docker compose up -d --build
   ```
3. Бэкенд API: `http://<vps-ip>:8000` (Swagger: `/docs`)
4. Админка: `http://<vps-ip>:5173` (через Nginx на порту 80)
5. Telegram-бот: запускается в контейнере `bot` (long-polling по умолчанию)

Одна команда:
```bash
make up
```

## Переменные окружения (.env)

См. `.env.example`. Ключевые:

- `DATABASE_URL` — строка подключения PostgreSQL (asyncpg).
- `REDIS_URL` — Redis.
- `SECRET_KEY`, `JWT_SECRET_KEY` — секреты сессий/токенов.
- `SUPERADMIN_EMAIL`, `SUPERADMIN_PASSWORD`, `SUPERADMIN_USERNAME` — создаваемый при старте супер-администратор.
- `TELEGRAM_BOT_TOKEN` — токен от @BotFather.
- `PAYMENT_PROVIDER` — `nowpayments` | `cryptomus` | `manual` (для разработки).
- `NOWPAYMENTS_API_KEY`, `NOWPAYMENTS_IPN_SECRET_KEY` — ключи NOWPayments.
- `CRYPTOMUS_MERCHANT_ID`, `CRYPTOMUS_API_KEY` — ключи Cryptomus.
- Кошельки: `TON_WALLET_ADDRESS`, `USDT_TON_WALLET_ADDRESS`, `USDT_TRON_WALLET_ADDRESS`, `USDT_POLYGON_WALLET_ADDRESS` — только публичные адреса. Приватные ключи в коде НЕ хранятся.

## Настройка Telegram-бота

1. Создайте бота через @BotFather, получите `TELEGRAM_BOT_TOKEN`.
2. Укажите токен в `.env`.
3. По умолчанию бот работает в режиме long-polling (`POLLING=1`, `USE_WEBHOOK=0`) — подходит для VPS с исходящим интернетом.
4. Для вебхука: `USE_WEBHOOK=1`, `WEBHOOK_HOST=https://<domain>`, `WEBHOOK_SECRET=<секрет>`. В FastAPI endpoint `POST /api/v1/webhooks/telegram` проверяет `X-Telegram-Bot-Api-Secret-Token`.

Сценарий покупателя: `/start` → выбор города → выбор магазина → каталог (только наличие в этом магазине) → товар/фасовка/количество → корзина → оформление → криптооплата → после зачисления сообщение с номером заказа, адресом и часами работы магазина.

## Настройка криптовалютной оплаты

Реализован единый интерфейс `BasePaymentAdapter` (`app/payments/base.py`) и фабрика (`app/payments/factory.py`). Адаптеры:
- `app/payments/nowpayments.py` — NOWPayments (создание счетов, проверка оплаты, подпись webhook HMAC-SHA512).
- `app/payments/cryptomus.py` — Cryptomus.
- `app/payments/base.py` — `ManualAdapter` (только для разработки, НЕ для production).

Выбор провайдера через `PAYMENT_PROVIDER` в `.env`.

Логика оплаты: заказ → атомарный резерв остатков → создание крипто-счёта → пользователь получает адрес/сумму/ссылку → сервер проверяет транзакцию через API провайдера → после подтверждения заказ `paid`, клиенту приходит адрес самовывоза.

Безопасность платежей:
- уникальный ID транзакции, сумма, валюта, сеть, адрес получателя проверяются на сервере;
- идемпотентность (повторный webhook с тем же tx_id игнорируется);
- проверка подписи вебхука провайдера;
- журнал всех платёжных операций (`payments`, `payment_transactions`);
- оплата НЕ засчитывается по слову пользователя или скриншоту;
- приватные ключи кошельков не хранятся в коде.

## Админка (React)

Вход: `/login`. Тестовые учетные данные задаются в `.env` (`SUPERADMIN_USERNAME` / `SUPERADMIN_PASSWORD`), по умолчанию `admin` / `<из .env>`.

Разделы:
- **Dashboard** — заказы, оплаченные, выручка, товары, низкий остаток, магазины, последние заказы.
- **Города** — CRUD, вкл./откл.
- **Магазины** — CRUD, привязка к городу, адрес, телефон, часы, статус, сотрудники.
- **Категории** — CRUD, сортировка, изображение.
- **Товары** — CRUD, фото, описание, состав, страна, заваривание, фасовки.
- **Склад** — остатки по каждому магазину, поступление, списание, перемещение, корректировка, резерв, журнал, низкий остаток. Отрицательные остатки невозможны.
- **Заказы** — фильтры (город, магазин, статус, номер), состав, платёж, покупатель, смена статуса, отмена, возврат.
- **Платежи** — ID, заказ, криптовалюта, сеть, сумма, адрес, tx-хеш, статус, даты.
- **Пользователи** — Telegram ID, username, город, заказы, история, блокировка.
- **Настройки** — название, логотип, контакты, поддержка, оплата, время резерва, мин. сумма, тексты уведомлений.

RBAC (все права проверяются на бэкенде): Super Admin, Admin, Manager, Store Manager (доступ только к своему магазину).

## Статусы заказов

`pending_payment` → `paid` → `preparing` → `ready_for_pickup` → `completed`; также `cancelled`, `expired`, `refunded`. Переходы контролируются сервисом; любое изменение пишется в `order_status_history`.

## Тестирование

```bash
cd backend
python -m pytest tests/ -v
```
Покрыто: выбор города/магазина, фильтрация каталога по наличию, добавление/изменение в корзине с проверкой остатков, резерв и освобождение, конкурентная покупка последней единицы, создание заказа и платежа, проверка оплаты, идемпотентность вебхука, отмена заказа и снятие резерва, адрес самовывоза после оплаты, RBAC.

Все 17 тестов проходят.

## Наполнение тестовыми данными

```bash
cd backend
python -m app.seed
```
Создаёт 3 города, 4 магазина, 9 категорий, 20+ товаров с фасовками (50/100/250/500 г), разные остатки и супер-администратора из `.env`.

## Резервное копирование

```bash
bash scripts/backup.sh
```
Делает `pg_dump` базы в `./backups/`.

## Обновление

```bash
docker compose pull
docker compose up -d --build
docker compose exec backend alembic upgrade head
```

## Оставшиеся задачи (production)

- Подключить реальный NOWPayments/Cryptomus ключ (сейчас `PAYMENT_PROVIDER=manual` в `.env.example`).
- Настроить HTTPS (Let's Encrypt) перед использованием вебхуков платежей и Telegram.
- Добавить rate-limiting и WAF на边界.
- Настроить мониторинг и логирование (ELK/Loki).
- Регулярное тестирование восстановления из бэкапа.
