# Payment Processing Service

Асинхронный микросервис для обработки платежей

## Паттерны и гарантии

- **Outbox Pattern** — гарантия доставки событий через транзакционную запись
- **Idempotency** — защита от дублей через Idempotency-Key
- **Retry with Backoff** — повторные попытки с экспоненциальной задержкой
- **Dead Letter Queue** — изоляция неуспешных сообщений

## Запуск

### 1. Создание файла окружения

```bash
cp .env.example .env
```

### 2. Запуск с Docker Compose

```bash
docker-compose up -d --build
```

### 3. Проверка запуска

```bash
curl --location 'http://localhost:8000/health'
```

## API документация

После запуска откройте Swagger UI:
```
http://localhost:8000/docs
```

## Примеры использования

### Создание платежа

```bash
curl -X POST "http://localhost:8000/api/v1/payments" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(uuidgen)" \
  -d '{
    "amount": 1500.00,
    "currency": "RUB",
    "description": "Платёж за товар",
    "meta": {"order_id": "12345"},
    "webhook_url": "https://example.com/webhook"
  }'
```

### Получение информации о платеже

```bash
curl http://localhost:8000/api/v1/payments/{payment_id}
```




## Лицензия
MIT License
