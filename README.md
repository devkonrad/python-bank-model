
# EBANX Backend Challenge

A simple REST API for managing account balances and financial events, developed with Python and FastAPI.

## Features

- Account creation through deposits.
- Deposits into existing accounts.
- Withdrawals with insufficient balance protection.
- Transfers between accounts.
- Balance consultation.
- In-memory account storage.
- Thread-safe financial operations.
- Automated unit and API tests.

## Architecture

The project separates responsibilities into four layers:

- `api`: HTTP endpoints and request/response handling.
- `domain`: core account model.
- `services`: business rules and financial operations.
- `storage`: in-memory account storage.

This separation keeps business logic independent of the HTTP framework.

## Requirements

- Python 3.10+
- pip

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
uvicorn src.api.main:app --host 0.0.0.0 --port 8000
```

Interactive API documentation:

`http://localhost:8000/docs`

## Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/reset` | Clears all accounts |
| GET | `/balance?account_id=100` | Retrieves account balance |
| POST | `/event` | Processes financial events |

### Deposit

```json
{
  "type": "deposit",
  "destination": "100",
  "amount": 10
}
```

### Withdrawal

```json
{
  "type": "withdraw",
  "origin": "100",
  "amount": 5
}
```

### Transfer

```json
{
  "type": "transfer",
  "origin": "100",
  "destination": "200",
  "amount": 5
}
```

## Tests

Run the complete test suite:

```bash
python -m pytest -v
```

The test suite covers business rules and HTTP integration scenarios.

## Storage

Account data is stored in memory and is reset when the application process restarts. Persistence is intentionally not implemented, according to the challenge requirements.
