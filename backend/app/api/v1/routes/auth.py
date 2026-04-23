from fastapi import APIRouter

from app.schemas.common import ApiResponse
from app.schemas.auth import AuthProvidersResponse

router = APIRouter()


@router.get("/providers", response_model=ApiResponse[AuthProvidersResponse])
async def list_auth_providers() -> ApiResponse[AuthProvidersResponse]:
    return ApiResponse(
        data=AuthProvidersResponse(
            providers=[
                {
                    "name": "google",
                    "enabled": False,
                    "status": "planned",
                }
            ]
        )
    )
