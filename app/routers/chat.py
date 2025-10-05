from fastapi import APIRouter
from app.schemas.chat import ChatTurnRequest, ChatTurnResponse
from app.services.dialog_manager import handle_turn

router = APIRouter(prefix="/v1/chat", tags=["chat"])

@router.post("/turn", response_model=ChatTurnResponse)
def post_turn(payload: ChatTurnRequest):
    result = handle_turn(
        conversation_id=payload.conversation_id,
        channel=payload.channel,
        user_text=payload.text,
        language_hint=payload.language_hint,
    )
    return ChatTurnResponse(
        conversation_id=payload.conversation_id,
        detected_language=result["detected_language"],
        intent=result["intent"],
        confidence=result["confidence"],
        message_type=result["message_type"],
        prompt=result["prompt"],
        quick_replies=result.get("quick_replies", []),
        slots=result.get("slots", {}),
        missing_slots=result.get("missing_slots", []),
        action_recommendation=result.get("action_recommendation"),
        metadata={}
    )
