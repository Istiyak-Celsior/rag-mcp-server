from dataclasses import dataclass
from typing import Optional

@dataclass
class LLMResponse:
    result: Optional[str]
    answer_satisfied: float
    suggestion: str
