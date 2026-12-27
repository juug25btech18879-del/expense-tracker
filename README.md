# Expense Tracker

A FastAPI REST API with a responsive dashboard for tracking monthly spending.

## Run
    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    uvicorn main:app --reload

Dashboard: http://127.0.0.1:8000 and API docs: http://127.0.0.1:8000/docs

## API
| Method | Route | Action |
|---|---|---|
| GET | /api/expenses?month=YYYY-MM | List a month |
| POST | /api/expenses | Add |
| PUT | /api/expenses/{id} | Update |
| DELETE | /api/expenses/{id} | Delete |
