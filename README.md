# Expense Tracker API

A REST API to record daily expenses and see how much you spent, built with FastAPI and SQLite.

## Features
- Add, list, update and delete expenses
- Filter expenses by category
- Summary of the total spent and the total per category
- Input validation (an amount must be greater than 0)
- Data is stored in a SQLite database, so it survives restarts

## Setup
```
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
fastapi dev expense_api.py
```
Then open http://127.0.0.1:8000/docs to try the API.

## Endpoints
| Method | Path | Description |
|---|---|---|
| POST | /expenses | Add an expense |
| GET | /expenses | List all expenses (optional `?category=Food`) |
| GET | /expenses/{id} | Get one expense |
| PUT | /expenses/{id} | Update an expense |
| DELETE | /expenses/{id} | Delete an expense |
| GET | /summary | Total spent and total per category |

## Run the tests
```
python -m pytest
```

## Tech used
Python, FastAPI, Pydantic, SQLite, pytest

## Run with Docker
```
docker build -t expense-api .
docker run -p 8000:8000 -e DB_PATH=/data/expense.db -v expense-data:/data expense-api
```
Then open http://127.0.0.1:8000/docs

## Run with Docker Compose
'''
docker compose up --build

'''