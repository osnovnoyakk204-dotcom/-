# src/services/verification.py

from typing import Optional
from src.models.users import User
from src.services.db import get_user_by_id, update_user_status

async def verify_user(user_id: int) -> Optional[str]:
    user = await get_user_by_id(user_id)
    if user:
        if user.status == 'unverified':
            # Perform verification logic here
            user.status = 'verified'
            await update_user_status(user_id, user.status)
            return "User verified successfully."
        else:
            return "User is already verified."
    return "User not found."

async def check_verification_status(user_id: int) -> str:
    user = await get_user_by_id(user_id)
    if user:
        return f"User status: {user.status}"
    return "User not found."