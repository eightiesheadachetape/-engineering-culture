# Черга на консультацію

[![CI](https://github.com/eightiesheadachetape/-engineering-culture/actions/workflows/ci.yml/badge.svg)](https://github.com/eightiesheadachetape/-engineering-culture/actions/workflows/ci.yml)

## Призначення

Веб-сервіс на FastAPI для ведення черги студентів на консультацію з викладачами або менторами. Дозволяє створювати заявки на консультацію, переглядати поточну чергу, отримувати деталі конкретного запису та перевіряти доступність сервісу через `/health`. Продукт призначений для студентів і викладачів під час консультаційних годин.

## Вимоги

- **Python 3.12+** і **`make`** — для локального запуску, тестів і лінтера.
- **GitHub Codespaces** або **Docker** — для запуску готового образу з GHCR.

## Запуск

### У браузері через GitHub Codespaces

На сторінці репозиторію натисніть **Code** → **Codespaces** → **Create codespace on main** та дочекайтеся готовності середовища.

### Локально

```bash
git clone [https://github.com/eightiesheadachetape/-engineering-culture](https://github.com/eightiesheadachetape/-engineering-culture)
cd -engineering-culture
cp .env.example .env
make run
make test
