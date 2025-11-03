from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum

class ColorBlindnessType(str, Enum):
    PROTANOPIA = "protanopia"
    DEUTERANOPIA = "deuteranopia"
    TRITANOPIA = "tritanopia"

class CorrectionRequest(BaseModel):
    type: ColorBlindnessType
    strength: float = Field(default=1.0, ge=0.0, le=1.0)

class IshiharaAnswer(BaseModel):
    plate_number: int
    answer: Optional[str]
    correct_answer: str
    
class TestResult(BaseModel):
    score: int
    total: int
    diagnosis: str
    recommended_type: Optional[ColorBlindnessType]
