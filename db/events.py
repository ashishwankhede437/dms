from contextvars import ContextVar
from sqlalchemy import event
from sqlalchemy.orm import Session

# Holds current user id per request (thread-safe)
current_user_id: ContextVar[int | None] = ContextVar(
    "current_user_id",
    default=None
)

@event.listens_for(Session, "before_flush")
def set_audit_fields(session: Session, flush_context, instances):
    user_id = current_user_id.get()

    # New objects → created_by
    for obj in session.new:
        if hasattr(obj, "created_by") and obj.created_by is None:
            obj.created_by = user_id

    # Updated objects → updated_by
    for obj in session.dirty:
        if hasattr(obj, "updated_by"):
            obj.updated_by = user_id
            session.add(obj)
