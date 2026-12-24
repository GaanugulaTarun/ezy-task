from fastapi import APIRouter
from backend.schemas.assessment import VoiceProcessRequest, VoiceProcessResponse
from backend.services.voice_service import process_voice_input

router = APIRouter(tags=["Voice"])

@router.post("/voice/process", response_model=VoiceProcessResponse)
def process_voice(req: VoiceProcessRequest):
    """
    POST /api/voice/process
    Parses voice transcript text and extracts structured input parameters.
    """
    res = process_voice_input(
        transcript=req.transcript,
        question_type=req.question_type,
        lang=req.lang
    )
    return VoiceProcessResponse(**res)
