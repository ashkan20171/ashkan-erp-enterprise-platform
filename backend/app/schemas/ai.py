from pydantic import BaseModel, Field

class AiAskRequest(BaseModel):
    question: str = Field(min_length=2, max_length=4000)

class AiAskResponse(BaseModel):
    answer: str
    provider: str
    requires_approval: bool = False
