# PhotoSpace

Веб-платформа для фотографів та їхніх клієнтів для створення, керування та перегляду фотогалерей.

## Стек і ключові можливості

- **Backend:** Python 3.12+, Django 6.1, PostgreSQL 18 (`psycopg` 3)
- **Робота із зображеннями:** Pillow (пакетне завантаження фото, валідація типів і розмірів файлів, генерація мініатюр у форматі `RGB JPEG`)
- **Frontend:** Django Templates, Bootstrap 5
- **Безпека та якість:** розмежування прав власника (захист від IDOR), захист форм від Mass Assignment, атомарне видалення файлів через `transaction.on_commit`, 27 інтеграційних та юніт-тестів

## Вимоги

- Python 3.12+
- PostgreSQL 18

## Локальний запуск (Windows / PowerShell)

### 1. Клонування репозиторію та віртуальне середовище

```powershell
git clone https://github.com/edos-burmel/photospace.git
cd photospace
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 2. База даних PostgreSQL

Увійдіть у `psql` під користувачем `postgres` і створіть роль із правом `CREATEDB` (потрібне Django для створення тимчасової тестової бази) та базу даних `photospace`:

```sql
CREATE USER photospace_user WITH PASSWORD 'your_local_password' CREATEDB;
CREATE DATABASE photospace OWNER photospace_user;
```

### 3. Змінні оточення (`.env`)

Скопіюйте шаблон `.env.example` у `.env` та заповніть `SECRET_KEY` і параметри підключення до PostgreSQL (`DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`):

```powershell
Copy-Item .env.example .env
```

### 4. Міграції, тести та запуск сервера

```powershell
.\venv\Scripts\python.exe manage.py migrate
.\venv\Scripts\python.exe manage.py createsuperuser
.\venv\Scripts\python.exe manage.py test
.\venv\Scripts\python.exe manage.py runserver
```