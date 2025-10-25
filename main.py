from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any
import re

app = FastAPI(title="MIME Type Detector API")

# Add CORS middleware to handle preflight requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods including OPTIONS
    allow_headers=["*"],  # Allows all headers
)

class AttachmentRequest(BaseModel):
    attachments: Dict[str, Any]

class MimeTypeResponse(BaseModel):
    type: str

def detect_mime_type(data_uri: str) -> str:
    """
    Detect MIME type from data URI and categorize it.
    Returns: "image", "text", "application", or "unknown"
    """
    if not data_uri or not isinstance(data_uri, str):
        return "unknown"
    
    # Extract MIME type from data URI using regex
    match = re.match(r'data:([^;]+);', data_uri)
    if not match:
        return "unknown"
    
    mime_type = match.group(1).lower()
    
    # Categorize MIME type according to requirements
    if mime_type.startswith('image/'):
        return "image"
    elif mime_type.startswith('text/'):
        return "text"
    elif mime_type.startswith('application/'):
        return "application"
    else:
        return "unknown"

@app.post("/file", response_model=MimeTypeResponse)
async def detect_file_type(request: AttachmentRequest):
    """
    Detect MIME type from data URI in attachments
    """
    try:
        attachments = request.attachments
        
        # Check if url exists in attachments
        if "url" not in attachments:
            return MimeTypeResponse(type="unknown")
        
        data_uri = attachments["url"]
        
        # Validate it's a data URI
        if not data_uri or not data_uri.startswith('data:'):
            return MimeTypeResponse(type="unknown")
        
        # Detect MIME type
        mime_category = detect_mime_type(data_uri)
        return MimeTypeResponse(type=mime_category)
        
    except Exception:
        # Return unknown for any errors
        return MimeTypeResponse(type="unknown")

@app.get("/")
async def root():
    return {"message": "MIME Type Detector API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

# Add OPTIONS handler for /file endpoint to handle preflight requests
@app.options("/file")
async def options_file():
    return {"message": "OK"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
