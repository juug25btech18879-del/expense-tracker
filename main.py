import hashlib
import secrets
import sqlite3
import time
from contextlib import closing
from datetime import date
from typing import Literal
from fastapi import Cookie, Depends, FastAPI, HTTPException, Response
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

app = FastAPI(title="Expense Tracker API")
DB = "expenses.db"
Category = Literal["Food", "Travel", "Bills", "Shopping", "Study", "Other"]

class Expense(BaseModel):
    title: str = Field(min_length=1, max_length=80)
    amount: float = Field(gt=0, le=10_000_000)
    category: Category
    spent_on: date

def query(sql, params=()):
    with closing(sqlite3.connect(DB)) as con, con:
        con.row_factory = sqlite3.Row
        cur = con.execute(sql, params)
        return [dict(r) for r in cur.fetchall()], cur

def init():
    query("CREATE TABLE IF NOT EXISTS expenses (id INTEGER PRIMARY KEY, title TEXT, amount REAL, category TEXT, spent_on TEXT)")
    query("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT UNIQUE, salt BLOB, password BLOB)")
    query("CREATE TABLE IF NOT EXISTS sessions (token TEXT PRIMARY KEY, user_id INTEGER, expires REAL)")
    columns, _ = query("PRAGMA table_info(expenses)")
    if "user_id" not in [c["name"] for c in columns]:
        query("ALTER TABLE expenses ADD COLUMN user_id INTEGER")

init()

class Credentials(BaseModel):
    username: str = Field(pattern=r"^[A-Za-z0-9_]{3,30}$")
    password: str = Field(min_length=8, max_length=128)

def hash_password(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600_000)

def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()

def start_session(response, user_id):
    token = secrets.token_urlsafe(32)
    query("INSERT INTO sessions VALUES (?,?,?)", (digest(token), user_id, time.time() + 7 * 86400))
    response.set_cookie("session", token, max_age=7 * 86400, httponly=True, samesite="strict")

def current_user(session: str = Cookie("")):
    rows, _ = query("SELECT u.id, u.username FROM sessions s JOIN users u ON u.id=s.user_id "
                    "WHERE s.token=? AND s.expires>?", (digest(session), time.time()))
    if not rows:
        raise HTTPException(401, "Please log in")
    return rows[0]

@app.post("/api/register", status_code=201)
def register(c: Credentials, response: Response):
    salt = secrets.token_bytes(16)
    try:
        _, cur = query("INSERT INTO users (username,salt,password) VALUES (?,?,?)",
                       (c.username.lower(), salt, hash_password(c.password, salt)))
    except sqlite3.IntegrityError:
        raise HTTPException(409, "That username is taken")
    # Expenses saved before accounts existed go to the first account
    query("UPDATE expenses SET user_id=? WHERE user_id IS NULL", (cur.lastrowid,))
    start_session(response, cur.lastrowid)
    return {"username": c.username.lower()}

@app.post("/api/login")
def login(c: Credentials, response: Response):
    rows, _ = query("SELECT * FROM users WHERE username=?", (c.username.lower(),))
    if not rows or not secrets.compare_digest(rows[0]["password"], hash_password(c.password, rows[0]["salt"])):
        raise HTTPException(401, "Wrong username or password")
    start_session(response, rows[0]["id"])
    return {"username": rows[0]["username"]}

@app.post("/api/logout", status_code=204)
def logout(response: Response, session: str = Cookie("")):
    query("DELETE FROM sessions WHERE token=?", (digest(session),))
    response.delete_cookie("session")

@app.get("/api/me")
def me(user=Depends(current_user)):
    return {"username": user["username"]}

@app.get("/login")
def login_page():
    return FileResponse("static/login.html")

def values(e: Expense):
    return (e.title, round(e.amount, 2), e.category, e.spent_on.isoformat())

@app.get("/")
def home():
    return FileResponse("static/index.html")

@app.get("/api/expenses")
def list_expenses(month: str, user=Depends(current_user)):
    rows, _ = query("SELECT * FROM expenses WHERE substr(spent_on,1,7)=? AND user_id=? "
                    "ORDER BY spent_on DESC, id DESC", (month, user["id"]))
    return rows

@app.post("/api/expenses", status_code=201)
def add_expense(e: Expense, user=Depends(current_user)):
    _, cur = query("INSERT INTO expenses (title,amount,category,spent_on,user_id) VALUES (?,?,?,?,?)", (*values(e), user["id"]))
    return {"id": cur.lastrowid, **e.model_dump()}

@app.put("/api/expenses/{expense_id}")
def update_expense(expense_id: int, e: Expense, user=Depends(current_user)):
    _, cur = query("UPDATE expenses SET title=?,amount=?,category=?,spent_on=? WHERE id=? AND user_id=?",
                   (*values(e), expense_id, user["id"]))
    if not cur.rowcount:
        raise HTTPException(404, "Expense not found")
    return {"id": expense_id, **e.model_dump()}

@app.delete("/api/expenses/{expense_id}", status_code=204)
def delete_expense(expense_id: int, user=Depends(current_user)):
    _, cur = query("DELETE FROM expenses WHERE id=? AND user_id=?", (expense_id, user["id"]))
    if not cur.rowcount:
        raise HTTPException(404, "Expense not found")
