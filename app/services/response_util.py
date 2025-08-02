from app.schemas.response import APIResponse
from typing import Optional

def success_response(data: Optional[any], message: str) -> APIResponse:
    return APIResponse(error_code=0, success=True, message=message, data=data)

def error_response(message: str, code: int = 1) -> APIResponse:
    return APIResponse(error_code=code, success=False, message=message)
