from pydantic import BaseModel, Field
from typing import Optional

class ResearchRequest(BaseModel):
    query: str
    mode: str = Field(..., pattern="^(quick|deep)$") # Enforce "quick" or "deep"
    user_id: str

class ResearchResponse(BaseModel):
    answer: str
    sources: list[str]
    cost: float
    latency: float