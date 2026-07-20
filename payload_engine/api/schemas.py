from pydantic import BaseModel, Field


class RecommendationRequest(BaseModel):
    query: str = Field(
        ...,
        description="Natural language query or vulnerability description"
    )

    top_k: int = Field(
        default=5,
        ge=1,
        le=20,
        description="Number of payloads to return"
    )


class PayloadRecommendation(BaseModel):
    payload: str
    attack_family: str
    source: str
    similarity: float


class RecommendationResponse(BaseModel):
    predicted_attack_family: str
    confidence: float
    recommendations: list[PayloadRecommendation]
