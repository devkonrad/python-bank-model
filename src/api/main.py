
from decimal import Decimal
from typing import Literal

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel

from src.services.event_service import EventService
from src.services.exceptions import (
    AccountNotFoundError,
    InsufficientFundsError,
    InvalidAmountError,
)
from src.storage.account_store import AccountStore


store = AccountStore()
event_service = EventService(store)

app = FastAPI(
    title="EBANX API",
    description="Simple account balance and transaction API",
    version="1.0.0",
)


class EventRequest(BaseModel):
    type: Literal["deposit", "withdraw", "transfer"]
    amount: Decimal
    origin: str | None = None
    destination: str | None = None


def serialize_balance(balance: Decimal) -> int | float:
    if balance == balance.to_integral_value():
        return int(balance)

    return float(balance)


@app.post("/reset")
def reset():
    event_service.reset()
    return Response(
        content="OK",
        status_code=200,
        media_type="text/plain",
    )


@app.get("/balance")
def get_balance(account_id: str = Query(...)):
    try:
        balance = event_service.get_balance(account_id)

        return Response(
            content=str(balance),
            status_code=200,
            media_type="application/json",
        )

    except AccountNotFoundError:
        return Response(
            content="0",
            status_code=404,
            media_type="application/json",
        )


@app.post("/event", status_code=201)
def process_event(event: EventRequest):
    try:
        if event.type == "deposit":
            if event.destination is None:
                raise HTTPException(
                    status_code=400,
                    detail="Destination is required",
                )

            account = event_service.deposit(
                event.destination,
                event.amount,
            )

            return JSONResponse(
                status_code=201,
                content={
                    "destination": {
                        "id": account.id,
                        "balance": serialize_balance(account.balance),
                    }
                },
            )

        if event.type == "withdraw":
            if event.origin is None:
                raise HTTPException(
                    status_code=400,
                    detail="Origin is required",
                )

            account = event_service.withdraw(
                event.origin,
                event.amount,
            )

            return JSONResponse(
                status_code=201,
                content={
                    "origin": {
                        "id": account.id,
                        "balance": serialize_balance(account.balance),
                    }
                },
            )

        if event.type == "transfer":
            if event.origin is None or event.destination is None:
                raise HTTPException(
                    status_code=400,
                    detail="Origin and destination are required",
                )

            origin, destination = event_service.transfer(
                event.origin,
                event.destination,
                event.amount,
            )

            return JSONResponse(
                status_code=201,
                content={
                    "origin": {
                        "id": origin.id,
                        "balance": serialize_balance(origin.balance),
                    },
                    "destination": {
                        "id": destination.id,
                        "balance": serialize_balance(destination.balance),
                    },
                },
            )

    except (AccountNotFoundError, InsufficientFundsError):
        return Response(
            content="0",
            status_code=404,
            media_type="application/json",
        )

    except InvalidAmountError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )
