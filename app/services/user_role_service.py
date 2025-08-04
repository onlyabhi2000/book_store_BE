from fastapi import Depends, HTTPException
from app.core.deps import get_current_user
from app.models.user import User

def admin_only(user: User = Depends(get_current_user)):
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admins only")
    return user

def employee_or_admin(user: User = Depends(get_current_user)):
    if user.role not in ["admin", "employee"]:
        raise HTTPException(status_code=403, detail="Unauthorized")
    return user
