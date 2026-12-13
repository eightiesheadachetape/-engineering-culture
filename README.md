# Черга на консультацію

[![CI](https://github.com/eightiesheadachetape/-engineering-culture/actions/workflows/ci.yml/badge.svg)](https://github.com/eightiesheadachetape/-engineering-culture/actions/workflows/ci.yml)

Веб-сервіс на FastAPI для ведення черги студентів на консультацію з
викладачами або менторами. Дозволяє створювати заявки на консультацію,
переглядати поточну чергу, отримувати деталі конкретного запису та перевіряти
доступність сервісу через `/health`. Продукт призначений для студентів і
викладачів під час консультаційних годин.

## Що потрібно мати встановленим

- **Python 3.12+** та **`make`** — для локального запуску, тестів і лінтера.
- **GitHub Codespaces** — альтернатива в браузері без локального встановлення
  інструментів (Docker знадобиться пізніше, з ЛР6).

## Запуск

### У браузері через GitHub Codespaces

На сторінці репозиторію натисніть **Code** → **Codespaces** → **Create codespace on main**
та дочекайтеся готовності середовища.

### Локально

```bash
git clone [https://github.com/eightiesheadachetape/-engineering-culture](https://github.com/eightiesheadachetape/-engineering-culture)
cd -engineering-culture
cp .env.example .env
make run

## Запуск з релізу

docker run --rm -p 8000:8000 ghcr.io/eightiesheadachetape/-engineering-culture:v0.1.0

## Тести і лінтер

Для запуску тестів і перевірки стилю коду виконайте `make test` та `make lint`:

```bash
make test
make lint