# Video Generator: Telegram + Flask + VPS

## 1) Local setup

1. Create `.env`:
   - `PROXY_API_KEY=...`
   - `BOT_TOKEN=...`
2. Install dependencies:
   - `pip install -r requirements.txt`
3. Run Flask:
   - `python app.py`
4. Run bot:
   - `python bot.py`

## 2) Flask routes

- `GET /` UI page
- `POST /generate` start generation (`{"prompt":"..."}`)
- `GET /status/<task_id>` current status/progress
- `GET /download/<task_id>` download MP4 when completed

## 3) VPS deploy (24/7)

1. SSH to server:
   - `ssh root@YOUR_SERVER_IP`
2. Install packages:
   - `apt update && apt upgrade -y`
   - `apt install python3-venv git screen -y`
3. Clone repo and install:
   - `git clone <repo_url>`
   - `cd <repo_dir>`
   - `python3 -m venv venv`
   - `source venv/bin/activate`
   - `pip install -r requirements.txt`
4. Create `.env` on VPS with `PROXY_API_KEY` and `BOT_TOKEN`.

### Start Flask in screen

- `screen -S site`
- `source venv/bin/activate`
- `python app.py`
- Detach: `Ctrl+A`, then `D`

### Start Telegram bot in screen

- `screen -S bot`
- `source venv/bin/activate`
- `python bot.py`
- Detach: `Ctrl+A`, then `D`

### Check sessions

- `screen -ls`
- Reattach: `screen -r site` or `screen -r bot`

## 4) Production notes

- `app.py` already runs with `host="0.0.0.0"` and `debug=False`.
- Keep `.env` out of git.
