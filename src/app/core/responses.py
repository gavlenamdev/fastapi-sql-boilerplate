"""Standard JSON envelope helpers."""

from typing import Any

from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse


def success_response(
    data: Any = None,
    message: str = "Success",
    status_code: int = 200,
) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "status": True,
            "message": message,
            "data": jsonable_encoder(data if data is not None else {}),
        },
    )


def error_response(
    message: str,
    status_code: int = 400,
    data: Any = None,
) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "status": False,
            "message": message,
            "data": jsonable_encoder(data if data is not None else {}),
        },
    )
