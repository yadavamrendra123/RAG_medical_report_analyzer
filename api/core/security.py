from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from typing import Optional
import os
from pydantic import BaseModel

# Mock OIDC/Auth for local dev
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

class User(BaseModel):
    id: str
    username: str
    role: str = "clinician" # admin, clinician, auditor

async def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    """
    Validate token and return current user.
    In production, this would verify JWT signature against OIDC provider (Okta/Auth0).
    """
    # For local dev, we accept a dummy token or just return a mock user if token is present
    if os.getenv("ENVIRONMENT", "development") == "development":
        return User(id="mock-user-1", username="dr_smith", role="clinician")
    
    # Real JWT validation logic here
    if token != "valid-token":
         raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return User(id="user-123", username="production_user", role="clinician")

def require_role(role: str):
    def role_checker(user: User = Depends(get_current_user)):
        if user.role != role and user.role != "admin":
             raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Operation not permitted",
            )
        return user
    return role_checker
