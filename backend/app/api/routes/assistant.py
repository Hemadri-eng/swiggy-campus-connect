"""BiteMate AI Assistant conversation routes."""
import secrets
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.ai.bitemate.engine import process_bitemate_message
from app.core.deps import get_optional_user
from app.database.session import get_db
from app.models.models import AIConversation, AIMessage, User
from app.schemas.schemas import BiteMateChatRequest

router = APIRouter(prefix="/assistant", tags=["BiteMate AI Assistant"])


@router.post("/chat")
async def chat_with_bitemate(
    payload: BiteMateChatRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    session_token = payload.session_token or secrets.token_hex(16)
    conv = None
    if payload.conversation_id:
        conv = db.query(AIConversation).filter(AIConversation.id == payload.conversation_id).first()
    if not conv:
        conv = AIConversation(
            user_id=current_user.id if current_user else None,
            session_token=session_token,
            title=payload.message[:60],
            location_slug=payload.location_slug,
        )
        db.add(conv)
        db.flush()

    db.add(AIMessage(conversation_id=conv.id, role="user", content=payload.message, meta={}))

    result = await process_bitemate_message(
        db=db,
        message=payload.message,
        location_slug=payload.location_slug,
        veg_only=payload.veg_only,
        budget_hint=payload.budget_hint,
    )

    db.add(AIMessage(
        conversation_id=conv.id,
        role="assistant",
        content=result["reply"],
        meta={
            "intent": result["intent"],
            "engine": result["engine"],
            "source_mode": result["source_mode"],
            "recommended_restaurants": result["recommended_restaurants"],
            "event_suggestion": result["event_suggestion"],
        },
    ))
    db.commit()

    return {
        "conversation_id": conv.id,
        "session_token": conv.session_token,
        **result,
    }


@router.get("/conversations")
def list_conversations(
    session_token: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    q = db.query(AIConversation).options(joinedload(AIConversation.messages))
    if current_user:
        q = q.filter(AIConversation.user_id == current_user.id)
    elif session_token:
        q = q.filter(AIConversation.session_token == session_token)
    else:
        return []
    convs = q.order_by(AIConversation.updated_at.desc()).limit(15).all()
    return [
        {
            "id": c.id,
            "title": c.title,
            "location_slug": c.location_slug,
            "message_count": len(c.messages),
            "messages": [
                {"id": m.id, "role": m.role, "content": m.content, "meta": m.meta, "created_at": m.created_at.isoformat() if m.created_at else None}
                for m in sorted(c.messages, key=lambda x: x.created_at)
            ],
        }
        for c in convs
    ]
