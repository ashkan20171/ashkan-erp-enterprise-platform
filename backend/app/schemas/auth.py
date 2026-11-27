from pydantic import BaseModel, Field
class LoginRequest(BaseModel):
    username: str
    password: str = Field(min_length=8)
class TokenResponse(BaseModel):
    access_token: str = ''
    token_type: str = 'bearer'
    expires_in: int = 0
    refresh_token: str | None = None
    mfa_required: bool = False
    mfa_token: str | None = None
class RefreshRequest(BaseModel):
    refresh_token: str
class MfaLoginRequest(BaseModel):
    mfa_token: str
    code: str = Field(min_length=6, max_length=12)
class MeResponse(BaseModel):
    id: int
    username: str
    full_name: str
    role: str
