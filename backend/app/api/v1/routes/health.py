from fastapi import APIRouter

from app.schemas.common import ApiResponse, HealthResponse

router = APIRouter()


@router.get("/health", response_model=ApiResponse[HealthResponse])
async def health_check() -> ApiResponse[HealthResponse]:
    return ApiResponse(data=HealthResponse(status="ok"))
