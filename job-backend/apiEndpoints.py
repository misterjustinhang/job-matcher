# libraries/modules for useful file operations
from pathlib import Path

# libaries/modules for backend 
from fastapi import FastAPI, UploadFile, File, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

# modules I created
from resumeParser import parse_resume
from jobCall import fetch_jobs_from_jsearch  
from embeddingModel import save_jobs_to_db, search_matching_jobs
from scheduler import scheduler  
from queryConstruct import extract_search_query_from_resume

MAX_FILE_SIZE = 10 * 1024 * 1024 # set maximum file size to prevent ZIP bombs and prevent server from being overwhelmed with big file

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Start the background scheduler
    scheduler.start()
    print("APScheduler started successfully.")
    yield
    # Cleanly stop the scheduler when FastAPI stops
    scheduler.shutdown()
    print("APScheduler shut down.")

app = FastAPI(lifespan=lifespan)

# Enable CORS (Cross-Origin Resource Sharing) for your React + Vite dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # what servers you are sharing resources with
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Directory to save uploaded files
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# List of allowed MIME (Media) types
ALLOWED_MIME_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
}

@app.post("/upload/")
async def upload_file(file: UploadFile = File(...)):
    # Validate Media type on the server side
    if file.content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file type. Only PDF and DOCX files are allowed."
        )
    
    # Santize filename to prevent Path traversal attacks
    safe_filename = Path(file.filename).name
    if not safe_filename:
        raise HTTPException(status_code=400, detail="Invalid filename.")

    # Define target file path    
    file_path = UPLOAD_DIR / safe_filename
    
    # Save the file chunks to disk safely
    try:
        # check the size of file
        contents = await file.read()
        if len(contents) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail="File recieved is too large. Maximum size allowed is 10MB."
                )

        # save file to uploads directory (temporarily)
        with file_path.open("wb") as buffer:
            buffer.write(contents)

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred while saving the file: {str(e)}"
        )

    # parse the resume with help of resume parser module
    try:
        resume_text = parse_resume(file_path)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Could not extract text from resume: {str(e)}"
        )

    # test if parsing worked
    print(f"Successfully parsed {file.filename}. Preview:\n{resume_text[:300]}...")   

    dynamic_query = extract_search_query_from_resume(resume_text)
    print(f"🔍 Dynamic job query: '{dynamic_query}'")

    # Fetch fresh jobs from JSearch API tailored to a major/field
    raw_jobs = fetch_jobs_from_jsearch(query=dynamic_query, location="United States")
    
    # save fetched jobs and their generated embeddings to PostgreSQL
    save_jobs_to_db(raw_jobs)

    # Perform semantic search using pgvector
    matched_jobs = search_matching_jobs(resume_text, limit=5)

    return {
        "filename": file.filename,
        "message": "Resume successfully uploaded, parsed, and matched against jobs within database.",
        "matches": matched_jobs
    }
