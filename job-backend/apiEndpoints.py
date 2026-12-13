# modules for scheduling and to help with file handling
from contextlib import asynccontextmanager
from pathlib import Path

# modules essential to backend
from fastapi import FastAPI, File, HTTPException, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware

# modules I've created
from embeddingModel import PgVectorJobRepository, SentenceTransformerEmbeddingGenerator
from interfaces import ResumeParser
from jobCall import JSearchJobFetcher
from matcher_service import JobMatchingService
from queryConstruct import DisciplineFuzzyQueryExtractor
from resumeParser import parse_resume as default_parse_resume
from scheduler import scheduler

MAX_FILE_SIZE = 10 * 1024 * 1024
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

ALLOWED_MIME_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}


class DefaultFileResumeParser(ResumeParser):
    def parse(self, file_path: Path) -> str:
        return default_parse_resume(file_path)


def build_matching_service() -> JobMatchingService:
    return JobMatchingService(
        resume_parser=DefaultFileResumeParser(),
        query_extractor=DisciplineFuzzyQueryExtractor(),
        job_fetcher=JSearchJobFetcher(),
        embedding_generator=SentenceTransformerEmbeddingGenerator(),
        job_repository=PgVectorJobRepository(),
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler.start()
    print("APScheduler started successfully.")
    yield
    scheduler.shutdown()
    print("APScheduler shut down.")


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_matching_service() -> JobMatchingService:
    service = getattr(app.state, "matching_service", None)
    if service is None:
        service = build_matching_service()
        app.state.matching_service = service
    return service


@app.post("/upload/")
async def upload_file(file: UploadFile = File(...)):
    if file.content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file type. Only PDF and DOCX files are allowed.",
        )

    safe_filename = Path(file.filename).name if file.filename else ""
    if not safe_filename:
        raise HTTPException(status_code=400, detail="Invalid filename.")

    file_path = UPLOAD_DIR / safe_filename

    try:
        contents = await file.read()
        if len(contents) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail="File recieved is too large. Maximum size allowed is 10MB.",
            )
        with file_path.open("wb") as buffer:
            buffer.write(contents)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred while saving the file: {str(e)}",
        )

    service = get_matching_service()

    try:
        result = service.match_resume_file(file_path)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Could not process resume: {str(e)}",
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Could not extract text from resume: {str(e)}",
        )

    print(f"Successfully parsed {file.filename}. Preview:\n{result['resume_text'][:300]}...")
    print(f"🔍 Dynamic job query: '{result['query']}'")

    return {
        "filename": file.filename,
        "message": "Resume successfully uploaded, parsed, and matched against jobs within database.",
        "matches": result["matches"],
    }