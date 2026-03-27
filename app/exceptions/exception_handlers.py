from fastapi import Request
from fastapi.responses import JSONResponse
from app.exceptions.custom_exceptions import (
    NotFoundException,
    ValidationException,
    BusinessRuleException,
    UnauthorizedException,
    DuplicateException,
)


async def not_found_handler(request: Request, exc: NotFoundException):
    return JSONResponse(
        status_code=404,
        content={"error": "Not Found", "detail": str(exc)},
    )


async def validation_exception_handler(request: Request, exc: ValidationException):
    return JSONResponse(
        status_code=422,
        content={"error": "Validation Error", "detail": str(exc)},
    )


async def business_rule_handler(request: Request, exc: BusinessRuleException):
    return JSONResponse(
        status_code=400,
        content={"error": "Business Rule Violation", "detail": str(exc)},
    )


async def unauthorized_handler(request: Request, exc: UnauthorizedException):
    return JSONResponse(
        status_code=403,
        content={"error": "Forbidden", "detail": str(exc)},
    )


async def duplicate_handler(request: Request, exc: DuplicateException):
    return JSONResponse(
        status_code=409,
        content={"error": "Conflict", "detail": str(exc)},
    )


def register_exception_handlers(app):
    app.add_exception_handler(NotFoundException, not_found_handler)
    app.add_exception_handler(ValidationException, validation_exception_handler)
    app.add_exception_handler(BusinessRuleException, business_rule_handler)
    app.add_exception_handler(UnauthorizedException, unauthorized_handler)
    app.add_exception_handler(DuplicateException, duplicate_handler)
