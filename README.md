# Интернет-магазин (Django + PostgreSQL)

## Запуск проекта
1. Создать и активировать виртуальное окружение:
   - Windows PowerShell:
     ```powershell
     py -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
2. Установить зависимости:
   ```powershell
   pip install -r requirements.txt
   ```
3. Настроить `.env` (файл уже создан как пример, при необходимости поменяйте значения).
4. Создать БД и пользователя в PostgreSQL:
   - БД: `shop`
   - Пользователь: `shop_user`
   - Пароль: `StrongPass123` (заменить на свой)
5. Выполнить миграции:
   ```powershell
   python manage.py makemigrations
   python manage.py migrate
   ```
6. Создать суперпользователя:
   ```powershell
   python manage.py createsuperuser
   ```
7. Запустить сервер:
   ```powershell
   python manage.py runserver
   ```

## Приложения
- `catalog` — категории, товары, изображения товаров.
- `orders` — заказы и позиции заказа.
- `accounts` — заготовка для работы с аккаунтами.

## Команды
- Создать миграции: `python manage.py makemigrations`
- Применить миграции: `python manage.py migrate`
- Запуск dev-сервера: `python manage.py runserver`
- Админка: `http://127.0.0.1:8000/admin/`

## Данные админа
- Логин: создается при выполнении `python manage.py createsuperuser`
- Пароль: задается отдельно (не хранить в репозитории)

## Тестовый пользователь
- Логин: `demo_user`
- Пароль: `DemoPass123`
- Примечание: создайте пользователя через регистрацию или админку.

## Полезные URL
- Главная: `http://127.0.0.1:8000/`
- Вход: `http://127.0.0.1:8000/login/`
- Регистрация: `http://127.0.0.1:8000/accounts/register/`
- Мои заказы: `http://127.0.0.1:8000/my-orders/`

## Скриншоты
- Каталог/поиск
- Корзина
- Оформление заказа + “Мои заказы” или админка заказа
