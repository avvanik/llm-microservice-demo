"""
FastAPI main application for the LLM microservice demo.
"""

from typing import Dict, Any
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, field_validator

from db import get_db, create_tables, Document
from llm_client import get_llm_client, LLMClient


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    create_tables()
    yield
    # Shutdown
    pass


# Pydantic models for request/response
class ProcessRequest(BaseModel):
    text: str
    
    @field_validator('text')
    @classmethod
    def validate_text(cls, v):
        if not v or not v.strip():
            raise ValueError('Text cannot be empty')
        return v


class ProcessResponse(BaseModel):
    id: int
    input_text: str
    output_text: str
    created_at: str


# Create FastAPI app
app = FastAPI(
    title="LLM Microservice Demo",
    description="A demo microservice that processes text using LLMs",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/")
async def root():
    """Health check endpoint."""
    return {"message": "LLM Microservice Demo is running!"}


@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring."""
    return {"status": "healthy", "service": "llm-microservice-demo"}


@app.post("/process", response_model=ProcessResponse)
async def process_text(
    request: ProcessRequest,
    db: Session = Depends(get_db),
    llm_client: LLMClient = Depends(get_llm_client)
) -> ProcessResponse:
    """
    Process text using an LLM and store the result in the database.
    
    Args:
        request: Contains the text to process
        db: Database session
        llm_client: LLM client for processing text
        
    Returns:
        ProcessResponse with the processed result and metadata
    """
    try:
        # Process text using LLM
        processed_text = await llm_client.process_text(request.text)
        
        # Store in database
        db_document = Document(
            input_text=request.text,
            output_text=processed_text
        )
        db.add(db_document)
        db.commit()
        db.refresh(db_document)
        
        return ProcessResponse(
            id=db_document.id,
            input_text=db_document.input_text,
            output_text=db_document.output_text,
            created_at=db_document.created_at.isoformat()
        )
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Error processing text: {str(e)}"
        )


@app.get("/documents")
async def get_documents(
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """
    Retrieve processed documents from the database.
    
    Args:
        skip: Number of documents to skip
        limit: Maximum number of documents to return
        
    Returns:
        Dictionary containing documents and metadata
    """
    documents = db.query(Document).offset(skip).limit(limit).all()
    total = db.query(Document).count()
    
    return {
        "documents": [
            {
                "id": doc.id,
                "input_text": doc.input_text,
                "output_text": doc.output_text,
                "created_at": doc.created_at.isoformat()
            }
            for doc in documents
        ],
        "total": total,
        "skip": skip,
        "limit": limit
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
