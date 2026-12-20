# Runbook

## Як запустити

```bash
cp .env.example .env
make run

## Як перевірити, що сервіс живий

```bash
python3 tools/healthcheck.py [http://127.0.0.1:8000](http://127.0.0.1:8000)
curl -sf [http://127.0.0.1:8000/metrics](http://127.0.0.1:8000/metrics)
