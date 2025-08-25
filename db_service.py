from fastapi import FastAPI, Request, UploadFile, File, Form, Body
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os
import fitz  # PyMuPDF
import difflib
from pathlib import Path
import requests
from glob import glob
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

DATABASE_URL = "sqlite:///pdf_results.db"
engine = create_engine(DATABASE_URL)
Base = declarative_base()
SessionLocal = sessionmaker(bind=engine)

class PDFResult(Base):
    __tablename__ = "pdf_results"
    id = Column(Integer, primary_key=True, index=True)
    ip_address = Column(String(50))
    filename = Column(String(255))
    metadata = Column(Text)
    result = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(bind=engine)

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/upload_and_save")
async def upload_and_save(
    request: Request,
    pdf_file: UploadFile = File(...),
    metadata: str = Form("")
):
    # Save PDF file
    out_folder = "pdf_uploads"
    os.makedirs(out_folder, exist_ok=True)
    file_path = os.path.join(out_folder, pdf_file.filename)
    with open(file_path, "wb") as f:
        f.write(await pdf_file.read())
    # Dummy result (replace with your actual processing)
    result = f"Processed {pdf_file.filename} at {datetime.utcnow()}"
    # Get user IP
    ip_address = request.client.host
    # Save to DB
    db = SessionLocal()
    db_result = PDFResult(
        ip_address=ip_address,
        filename=pdf_file.filename,
        metadata=metadata,
        result=result,
        timestamp=datetime.utcnow()
    )
    db.add(db_result)
    db.commit()
    db.refresh(db_result)
    db.close()
    return JSONResponse({
        "message": "File uploaded and result saved to DB.",
        "db_id": db_result.id,
        "ip_address": ip_address,
        "filename": pdf_file.filename,
        "metadata": metadata,
        "result": result,
        "timestamp": db_result.timestamp.isoformat()
    })

if __name__ == "__main__":
    uvicorn.run("db_service:app", host="127.0.0.1", port=8001, reload=True)
