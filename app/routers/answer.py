from fastapi import APIRouter
from app.schemas.chat import ChatClassifyRequest, ChatAnswerResponse, Citation
from app.services.classifier import classify
from app.services.policies import decide_action
from app.services.rag_client import RAGClient
from app.core.config import settings

router = APIRouter(prefix="/v1/chat", tags=["chat"])

@router.post("/answer", response_model=ChatAnswerResponse)
def post_answer(payload: ChatClassifyRequest):
    # 1) classify first
    result = classify(payload.text, payload.language_hint)

    action = decide_action(
        result["intent"],
        result["confidence"],
        result["missing_slots"],
        result["safety_flags"]
    )

    # 2) If this is not a KB path, return guidance (no RAG call)
    if action != "answer_from_kb":
        return ChatAnswerResponse(
            conversation_id=payload.conversation_id,
            detected_language=result["detected_language"],
            intent=result["intent"],
            confidence=result["confidence"],
            action_recommendation=action,
            no_answer=True,
            reason="not_kb_route",
            metadata={"channel": payload.channel}
        )

    # 3) Call RAG (mock)
    rag = RAGClient()
    rag_res = rag.answer(
        conversation_id=payload.conversation_id,
        query_text=payload.text,
        lang=result["detected_language"],
        top_k=4,
        context={"entities": result["entities"]}
    )

    # 4) Enforce RAG policy thresholds
    ok_conf = rag_res.get("confidence", 0.0) >= settings.rag_min_confidence
    ok_citations = len(rag_res.get("citations", [])) >= settings.rag_min_citations

    if ok_conf and ok_citations and rag_res.get("answer"):
        return ChatAnswerResponse(
            conversation_id=payload.conversation_id,
            detected_language=result["detected_language"],
            intent=result["intent"],
            confidence=result["confidence"],
            action_recommendation="answer_from_kb",
            answer=rag_res["answer"],
            citations=[Citation(**c) for c in rag_res["citations"]],
            no_answer=False,
            metadata={
                "channel": payload.channel,
                "rag_confidence": rag_res["confidence"],
                **rag_res.get("metadata", {})
            }
        )

    # 5) No-answer fallback (let dialog offer ticket creation)
    return ChatAnswerResponse(
        conversation_id=payload.conversation_id,
        detected_language=result["detected_language"],
        intent=result["intent"],
        confidence=result["confidence"],
        action_recommendation="answer_from_kb",
        no_answer=True,
        reason="low_confidence_or_no_citations",
        metadata={
            "channel": payload.channel,
            "rag_confidence": rag_res.get("confidence", 0.0),
            **rag_res.get("metadata", {})
        }
    )
