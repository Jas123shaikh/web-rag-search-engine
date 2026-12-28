from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from ingest import ingest_websites
from pydantic import BaseModel, Field
from rag import ask_question

app = FastAPI(title="Web-RAG Search Engine API")

# allow react frontend (localhost:3000 or localhost:5173) to talk to FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class IngestRequest(BaseModel):
    urls: list[str]
    max_pages: int = Field(default=10, ge=1, le=50)

class QueryRequest(BaseModel):
    question: str


@app.get("/")
def health_check():
    return {"status": "running", "service": "Web-RAG Search Engine"}


@app.post("/ingest")
def ingest_endpoint(request:IngestRequest):
    if not request.urls:
        raise HTTPException(
            status_code=400, detail="Please provide at least one URL"
        )
    try:
        ingest_websites(request.urls,max_pages=request.max_pages)
        return {
            "status": "success",
            "message": f"Crawled and indexed {len(request.urls)} website(s).",
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@app.post("/ask")
def ask_endpoint(request: QueryRequest):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")
    try:
        return ask_question(request.question)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    