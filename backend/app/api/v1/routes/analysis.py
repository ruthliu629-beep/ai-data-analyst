from fastapi import APIRouter, File, Form, UploadFile
from fastapi import HTTPException, status

from app.schemas.common import ApiResponse
from app.schemas.analysis import AnalysisResponse
from app.services.analysis_service import AnalysisService

router = APIRouter()
analysis_service = AnalysisService()


@router.post("", response_model=ApiResponse[AnalysisResponse])
async def analyze_csv(
    file: UploadFile = File(...),
    question: str | None = Form(default=None),
) -> ApiResponse[AnalysisResponse]:
    """Analyze an uploaded CSV file and return structured output for the UI."""
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A CSV file is required.",
        )

    result = await analysis_service.analyze_upload(file=file, question=question)
    return ApiResponse(data=result)
