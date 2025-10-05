from fastapi import APIRouter
from app.schemas.chat import ChatClassifyRequest, ChatClassifyResponse
from app.schemas.nlu import EntityField
from app.services.classifier import classify
from app.services.policies import decide_action

router = APIRouter(prefix="/v1/chat", tags=["chat"])

@router.post("/classify", response_model=ChatClassifyResponse)
def post_classify(payload: ChatClassifyRequest):
    result = classify(payload.text, payload.language_hint)

    action = decide_action(
        result["intent"],
        result["confidence"],
        result["missing_slots"],
        result["safety_flags"]
    )

    # normalize entities to EntityField model
    entities = {k: EntityField(**v) for k, v in result["entities"].items()}

    return ChatClassifyResponse(
        conversation_id=payload.conversation_id,
        detected_language=result["detected_language"],
        intent=result["intent"],
        confidence=result["confidence"],
        entities=entities,
        missing_slots=result["missing_slots"],
        safety_flags=result["safety_flags"],
        action_recommendation=action,
        metadata={"channel": payload.channel}
    )
