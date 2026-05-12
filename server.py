"""
FastAPI backend for the AWS Architecture Generator.
Serves the architecture generation API for the ReactFlow frontend.

Usage:
    python server.py
    # or: uvicorn server:app --reload --port 8000
"""

import sys

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from src.config import GROQ_API_KEY, GROQ_MODEL
from src.pipeline.architecture_generator import generate_architecture

app = FastAPI(title="AWS Architecture Generator API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class GenerateRequest(BaseModel):
    prompt: str
    source: str = "local"


@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "model": GROQ_MODEL,
        "api_key_set": bool(GROQ_API_KEY),
    }


@app.post("/api/generate")
async def generate(req: GenerateRequest):
    if not GROQ_API_KEY:
        raise HTTPException(status_code=500, detail="GROQ_API_KEY is not set")

    try:
        print(f"[API] Processing request: {req.prompt[:50]}...")
        result = generate_architecture(req.prompt, source=req.source)
        
        # Check if the result has an out-of-scope error
        if isinstance(result, dict) and result.get("error") == "OUT_OF_SCOPE":
            print(f"[API] Out-of-scope query detected. Returning 400.")
            raise HTTPException(status_code=400, detail=result.get("message", "Query is out of scope"))
        
        print(f"[API] Returning result with {len(result.get('nodes', []))} nodes")
        return result
    except HTTPException:
        # Re-raise FastAPI HTTPException without modification
        raise
    except Exception as e:
        print(f"[API ERROR] {type(e).__name__}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn

    if not GROQ_API_KEY:
        print("ERROR: GROQ_API_KEY is not set in .env")
        sys.exit(1)
    print(f"Starting server with model: {GROQ_MODEL}")
    print("API:      http://localhost:8000/api/health")
    print("Frontend: http://localhost:5173  (run 'npm run dev' in frontend/)")
    uvicorn.run(app, host="0.0.0.0", port=8000)
