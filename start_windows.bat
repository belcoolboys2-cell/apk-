@echo off
chcp 65001 >nul
title Dust & Honor
where python >nul 2>nul
if errorlevel 1 (
    echo.
    echo  Python не найден!
    echo  1. Скачайте Python с https://www.python.org/downloads/
    echo  2. При установке ОБЯЗАТЕЛЬНО поставьте галочку "Add Python to PATH"
    echo  3. После установки запустите этот файл снова
    echo.
    pause
    exit /b
)
echo Устанавливаем движок игры (один раз)...
python -m pip install --quiet -r requirements.txt
echo Запускаем Dust & Honor...
python main.py
if errorlevel 1 (
    echo.
    echo  Произошла ошибка. Попробуйте выполнить вручную:
    echo  1. python -m pip install -r requirements.txt
    echo  2. python main.py
)
pause
