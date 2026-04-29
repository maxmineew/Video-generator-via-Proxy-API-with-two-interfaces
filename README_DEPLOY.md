# Инструкция деплоя на Beget VPS (24/7)

Проект: генератор видео через Proxy API с двумя интерфейсами:
- Telegram-бот (`bot.py`)
- Flask-сайт (`app.py`)

---

## 1) Что подготовить заранее

1. Репозиторий на GitHub с проектом (без `.env`).
2. Данные для `.env`:
   - `PROXY_API_KEY=...`
   - `BOT_TOKEN=...`
3. Активный VPS в Beget (Ubuntu 22.04/24.04).
4. Домен (опционально, но желательно для сайта).

---

## 2) Создание и первичная настройка VPS в Beget

1. В панели Beget создайте VPS с Ubuntu.
2. Получите `IP`, `root`-логин и пароль (или добавьте SSH-ключ).
3. Подключитесь по SSH:
   - `ssh root@IP_СЕРВЕРА`
4. Обновите систему:
   - `apt update && apt upgrade -y`
5. Установите пакеты:
   - `apt install -y python3 python3-venv python3-pip git screen nginx`

---

## 3) Загрузка проекта на сервер

1. Клонируйте репозиторий:
   - `git clone https://github.com/USER/REPO.git`
   - `cd REPO`
2. Создайте виртуальное окружение:
   - `python3 -m venv venv`
   - `source venv/bin/activate`
3. Установите зависимости:
   - `pip install -r requirements.txt`
4. Создайте `.env`:
   - `nano .env`
5. Заполните:
   - `PROXY_API_KEY=...`
   - `BOT_TOKEN=...`

---

## 4) Проверка локального запуска на сервере

Внутри `venv`:

1. Проверьте Flask:
   - `python app.py`
   - Откройте `http://IP_СЕРВЕРА:5000`
2. Остановите Flask (`Ctrl+C`).
3. Проверьте бота:
   - `python bot.py`
4. Напишите боту в Telegram.
5. Остановите бота (`Ctrl+C`).

---

## 5) Запуск 24/7 через screen

### Flask

1. `screen -S site`
2. `cd /root/REPO`
3. `source venv/bin/activate`
4. `python app.py`
5. Отсоединиться: `Ctrl+A`, затем `D`

### Telegram-бот

1. `screen -S bot`
2. `cd /root/REPO`
3. `source venv/bin/activate`
4. `python bot.py`
5. Отсоединиться: `Ctrl+A`, затем `D`

### Проверка сессий

- `screen -ls`
- Подключиться обратно:
  - `screen -r site`
  - `screen -r bot`

---

## 6) Публикация сайта через Nginx (домен)

Если у вас есть домен, направьте A-запись на IP VPS в DNS Beget.

1. Создайте конфиг Nginx:
   - `nano /etc/nginx/sites-available/video-generator`
2. Вставьте:

```nginx
server {
    listen 80;
    server_name your-domain.ru www.your-domain.ru;

    client_max_body_size 100M;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

3. Включите сайт:
   - `ln -s /etc/nginx/sites-available/video-generator /etc/nginx/sites-enabled/`
4. Проверка и перезапуск:
   - `nginx -t`
   - `systemctl restart nginx`
5. Откройте:
   - `http://your-domain.ru`

---

## 7) SSL (Let's Encrypt)

1. Установите certbot:
   - `apt install -y certbot python3-certbot-nginx`
2. Выпустите сертификат:
   - `certbot --nginx -d your-domain.ru -d www.your-domain.ru`
3. Проверьте автопродление:
   - `systemctl status certbot.timer`

---

## 8) Обновление проекта после деплоя

1. `screen -r site` -> `Ctrl+C`
2. `screen -r bot` -> `Ctrl+C`
3. `cd /root/REPO`
4. `git pull`
5. `source venv/bin/activate`
6. `pip install -r requirements.txt` (если менялись зависимости)
7. Снова запустите `app.py` и `bot.py` в screen-сессиях.

---

## 9) Частые проблемы

- Порт 5000 не открывается:
  - проверьте, что `app.py` запущен и слушает `0.0.0.0`.
- Бот молчит:
  - проверьте `BOT_TOKEN` в `.env` и логи в `screen -r bot`.
- Ошибка Proxy API:
  - проверьте `PROXY_API_KEY` и баланс аккаунта.

---

## 10) Важно по безопасности

- Никогда не коммитьте `.env`.
- Используйте `.gitignore` (уже добавлен в проект).
- Для production лучше перейти с `screen` на `systemd` (автоподнятие после перезагрузки).
