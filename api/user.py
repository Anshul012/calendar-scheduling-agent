import logging

from fastapi import APIRouter

from core.api_errors import internal_server_error
from services.user_service import get_users

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/users", tags=["Users"])


@router.get("")
def read_users():
    try:
        users = get_users()
        return {"success": True, "count": len(users), "users": users}
    except Exception:
        raise internal_server_error(logger)
