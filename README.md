<div align="center">

# 💸 Expense Tracker

**A FastAPI app with user accounts and an animated spending dashboard.**

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-REST_API-009688?logo=fastapi&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?logo=sqlite&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-Vanilla-F7DF1E?logo=javascript&logoColor=black)

</div>

## 📸 Screenshots

![Dashboard](screenshots/dashboard.png)

| Login | Add expense |
|:---:|:---:|
| ![Login page](screenshots/login.png) | ![Add expense popup](screenshots/add.png) |

## ✨ Features

- Separate accounts with register, log in and log out
- Add, edit and delete expenses
- Animated dashboard with monthly total, daily chart and category breakdown
- Monthly budget tracking (saved in your browser)
- Search, category filter and CSV export

## 🔒 Security

- Passwords are stored as salted PBKDF2 hashes
- Session cookies are HttpOnly and SameSite=Strict
- Every expense query is limited to the logged-in user

## 🚀 Quick start

```bash
git clone https://github.com/juug25btech18879-del/expense-tracker.git
cd expense-tracker
python -m venv venv
venv\Scripts\activate        # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Open `http://127.0.0.1:8000`. Interactive API docs are at `/docs`.

## 🔌 API

| Method | Route | Action |
|---|---|---|
| POST | `/api/register` | Create an account |
| POST | `/api/login` | Log in |
| POST | `/api/logout` | Log out |
| GET | `/api/me` | Current user |
| GET | `/api/expenses?month=YYYY-MM` | List a month |
| POST | `/api/expenses` | Add an expense |
| PUT | `/api/expenses/{id}` | Update an expense |
| DELETE | `/api/expenses/{id}` | Delete an expense |

## 🧪 Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

The tests cover login protection, add/edit/delete, input validation, logout and isolation between users.

## 🗺️ Roadmap

- [ ] Limit repeated login attempts
- [ ] Secure cookies for HTTPS
- [ ] Deploy a live demo
- [ ] Income and balance tracking
