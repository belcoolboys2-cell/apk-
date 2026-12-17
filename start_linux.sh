#!/usr/bin/env bash
cd "$(dirname "$0")"
if ! command -v python3 >/dev/null 2>&1; then
    echo "Python 3 не найден. Установите его: https://www.python.org/downloads/"
    exit 1
fi
echo "Устанавливаем движок игры (один раз)..."
python3 -m pip install --quiet -r requirements.txt
echo "Запускаем Dust & Honor..."
python3 main.py
