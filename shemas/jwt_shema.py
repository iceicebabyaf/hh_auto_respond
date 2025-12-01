from pydantic import BaseModel, Field
from typing import Optional

class TokenSchema(BaseModel):
    access_token: Optional[str] = Field(None, description="access token for API authorization")
    token_type: Optional[str] = Field(None)
    refresh_token: Optional[str] = Field(None, description="refresh token for API authorization")
    expires_in: Optional[int] = Field(None, description="token's lifetime")
    issued_at: Optional[float] = Field(None, description="time, when token appeared") 
    