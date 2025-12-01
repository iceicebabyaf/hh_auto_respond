from pydantic import BaseModel, Field
from typing import Optional

class TokenGigaSchema(BaseModel):
    access_token: Optional[str] = Field(None, description="access token for API authorization")
    token_type: Optional[str] = Field(None)
    expires_at: Optional[int] = Field(None, description="token's lifetime")
    issued_at: Optional[float] = Field(None, description="time, when token appeared") 
    