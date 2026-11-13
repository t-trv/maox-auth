"""Mọi lỗi trả về dạng {"detail": {"code": "...", "message": "..."}}."""

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class AppError(HTTPException):
    status = 400

    def __init__(self, code: str, message: str):
        super().__init__(self.status, detail={"code": code, "message": message})


class BadRequest(AppError): status = 400
class Unauthorized(AppError): status = 401
class Forbidden(AppError): status = 403
class NotFound(AppError): status = 404
class Conflict(AppError): status = 409
class Gone(AppError): status = 410
class Invalid(AppError): status = 422


def _body(code: str, message: str) -> dict:
    return {"detail": {"code": code, "message": message}}


def install(app: FastAPI) -> None:
    @app.exception_handler(HTTPException)
    async def http_error(_: Request, e: HTTPException) -> JSONResponse:
        if isinstance(e.detail, dict):
            return JSONResponse({"detail": e.detail}, e.status_code, headers=e.headers)
        return JSONResponse(_body(f"HTTP_{e.status_code}", str(e.detail)), e.status_code, headers=e.headers)

    @app.exception_handler(RequestValidationError)
    async def validation_error(_: Request, e: RequestValidationError) -> JSONResponse:
        first = e.errors()[0]
        where = ".".join(str(p) for p in first["loc"] if p != "body")
        return JSONResponse(_body("VALIDATION_ERROR", f"{where}: {first['msg']}" if where else first["msg"]), 422)
