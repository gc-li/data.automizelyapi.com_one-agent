"""Health check router — fixed /v1/whoami endpoint."""
from core.constants.http_code import HTTP_STATUS_CODE_MSG, HTTP_STATUS_CODE_TYPE
from fastapi import APIRouter
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from core.schemas.response import Meta, StandardResponse
from starlette.status import HTTP_200_OK

router = APIRouter()


@router.get("/v1/whoami")
def whoami() -> JSONResponse:
    """Health check endpoint.

    Returns:
        JSONResponse: Standard 200 OK response.
    """
    return JSONResponse(
        content=jsonable_encoder(
            StandardResponse(
                meta=Meta(
                    code=HTTP_200_OK,
                    type=HTTP_STATUS_CODE_TYPE[HTTP_200_OK],
                    message=HTTP_STATUS_CODE_MSG[HTTP_200_OK],
                )
            )
        )
    )
