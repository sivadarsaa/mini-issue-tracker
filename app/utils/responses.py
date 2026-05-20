from typing import Any

from app.schemas.common import ErrorResponse

ERROR_DESCRIPTIONS: dict[int, str] = {
    400: "Bad request.",
    401: "Authentication failed or token is missing.",
    403: "The authenticated user is not allowed to perform this action.",
    404: "The requested resource could not be found.",
    409: "The request conflicts with the current resource state.",
    422: "The request payload failed validation.",
}

ERROR_EXAMPLES: dict[int, dict[str, Any]] = {
    400: {
        "summary": "Bad request",
        "value": {
            "error": {
                "code": "bad_request",
                "message": "Assignee must be a project member or the project owner.",
                "details": None,
                "timestamp": "2026-05-20T02:09:00.619418Z",
            }
        },
    },
    401: {
        "summary": "Authentication required",
        "value": {
            "error": {
                "code": "unauthorized",
                "message": "Not authenticated.",
                "details": None,
                "timestamp": "2026-05-20T02:09:00.619418Z",
            }
        },
    },
    403: {
        "summary": "Forbidden",
        "value": {
            "error": {
                "code": "forbidden",
                "message": "You do not have access to this project.",
                "details": None,
                "timestamp": "2026-05-20T02:09:00.619418Z",
            }
        },
    },
    404: {
        "summary": "Not found",
        "value": {
            "error": {
                "code": "not_found",
                "message": "Project not found.",
                "details": None,
                "timestamp": "2026-05-20T02:09:00.619418Z",
            }
        },
    },
    409: {
        "summary": "Conflict",
        "value": {
            "error": {
                "code": "conflict",
                "message": "A user with this email already exists.",
                "details": None,
                "timestamp": "2026-05-20T02:09:00.619418Z",
            }
        },
    },
    422: {
        "summary": "Validation error",
        "value": {
            "error": {
                "code": "validation_error",
                "message": "Request validation failed.",
                "details": {
                    "errors": [
                        {
                            "type": "string_too_short",
                            "loc": ["body", "title"],
                            "msg": "String should have at least 1 character",
                            "input": "",
                            "ctx": {"min_length": 1},
                        }
                    ]
                },
                "timestamp": "2026-05-20T02:09:00.619418Z",
            }
        },
    },
}


def error_responses(*status_codes: int) -> dict[int, dict[str, Any]]:
    return {
        code: {
            "model": ErrorResponse,
            "description": ERROR_DESCRIPTIONS[code],
            "content": {
                "application/json": {
                    "example": ERROR_EXAMPLES[code]["value"],
                    "examples": {ERROR_EXAMPLES[code]["summary"]: ERROR_EXAMPLES[code]},
                }
            },
        }
        for code in status_codes
    }
