from pydantic import BaseModel, Field


class OllamaModel(BaseModel):
    model_name: str
    task_type: str
    complexity: str
    confidence: float = Field(ge=0, le=1)
    reason: str


class OllamaRoutingResponse(BaseModel):
    models: list[OllamaModel] = Field(
        min_length=1,
        max_length=3
    )

class OllamaLLMResponse(BaseModel):
    answer: str
    best_model: OllamaModel