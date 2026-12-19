# Flask API Automated Test Suite with Database Rollbacks

A Python Flask REST API with user registration, authentication, and task CRUD endpoints, paired with an isolated `pytest` suite utilizing SQLAlchemy savepoint transactions and automatic database rollbacks.

## Project Structure
- `app.py` — Flask application factory with `/api/register`, `/api/login`, `/api/tasks` (`GET`, `POST`), and `/api/tasks/<id>` (`PUT`, `DELETE`).
- `tests/conftest.py` — `pytest` fixtures providing an in-memory SQLite database session that wraps every test in a transaction and executes `transaction.rollback()` on teardown.
- `tests/test_api.py` — Automated tests covering registration, login, full CRUD lifecycle, and cross-test rollback isolation.

## How to Run Tests Locally
1. Install dependencies: `pip install -r requirements.txt`
2. Execute the test suite: `pytest -v`
