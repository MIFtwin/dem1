# Производственная система "Комфорт"

Веб-приложение для управления производством мебельной компании.

## Установка

1. Создайте виртуальное окружение:
```bash
python -m venv venv

venv\Scripts\activate  # Windows
venv/scripts/activate

pip install pandas --only-binary=:all:

pip install flask

pip install openpyxl

python app.py