"""
FastAPI interface for City Trivia Agent
Exposes HTTP endpoints for Railway deployment.
"""
import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from agent import get_trivia

# Initialize FastAPI app
app = FastAPI(
    title="City Trivia Agent",
    description="LangGraph-powered city trivia with geographic routing",
    version="1.0.0"
)


class CityRequest(BaseModel):
    """Request model for trivia endpoint."""
    city: str = Field(..., min_length=1, description="Name of the city")


class TriviaResponse(BaseModel):
    """Response model with all trivia details."""
    city: str
    continent: str
    is_latin_america: bool
    trivia_fact: str
    model_used: str
    language: str


@app.get("/")
async def root():
    """Root endpoint with API info."""
    return {
        "service": "City Trivia Agent",
        "status": "online",
        "endpoints": {
            "health": "/health",
            "trivia": "POST /trivia",
            "docs": "/docs"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint for Railway monitoring."""
    return {
        "status": "healthy",
        "service": "city-trivia-agent"
    }


@app.post("/trivia", response_model=TriviaResponse)
async def get_city_trivia(request: CityRequest):
    """
    Get trivia for a city.
    
    Latin American cities return Spanish trivia (gpt-4o).
    Other cities return English trivia (gpt-4o-mini).
    """
    try:
        result = get_trivia(request.city)
        return result
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing request: {str(e)}"
        )


# For local testing
if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
