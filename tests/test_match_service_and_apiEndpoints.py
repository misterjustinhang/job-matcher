import io
from pathlib import Path
from fastapi.testclient import TestClient

from apiEndpoints import app, get_matching_service
from matcherService import JobMatchingService
from tests.conftest import (
    FakeEmbeddingGenerator,
    FakeQueryExtractor,
    FakeResumeParser,
    InMemoryJobRepository,
    MockJobFetcher,
)


def build_test_service(
    resume_text: str = "Software Engineer with Python",
    query: str = "Software Engineer",
    jobs: list | None = None,
    search_results: list | None = None,
    parse_error: Exception | None = None,
):
    parser = FakeResumeParser(text=resume_text, error=parse_error)
    extractor = FakeQueryExtractor(query=query)
    fetcher = MockJobFetcher(jobs=jobs or [])
    embedder = FakeEmbeddingGenerator()
    repo = InMemoryJobRepository()
    repo.search_results = search_results or []

    service = JobMatchingService(
        resume_parser=parser,
        query_extractor=extractor,
        job_fetcher=fetcher,
        embedding_generator=embedder,
        job_repository=repo,
    )
    return service, parser, extractor, fetcher, embedder, repo


def test_service_end_to_end_with_mocks(tmp_path: Path, sample_jobs):
    resume_file = tmp_path / "resume.pdf"
    resume_file.write_bytes(b"%PDF-1.4 fake")

    expected_matches = [{"job_id": "job-1", "job_title": "Junior Backend Engineer", "match_score": 91.2}]
    service, parser, extractor, fetcher, embedder, repo = build_test_service(
        resume_text="B.S. in Computer Science",
        query="Software Engineer",
        jobs=sample_jobs,
        search_results=expected_matches,
    )

    result = service.match_resume_file(resume_file)

    assert result["query"] == "Software Engineer"
    assert result["matches"] == expected_matches
    assert len(parser.parsed_paths) == 1
    assert extractor.seen_texts == ["B.S. in Computer Science"]
    assert fetcher.calls == [("Software Engineer", "United States")]
    assert repo.save_calls == 1
    assert len(embedder.calls) > 0


def test_service_respects_custom_location_and_limit(tmp_path: Path):
    resume_file = tmp_path / "resume.docx"
    resume_file.write_bytes(b"PK fake docx")

    service, _, _, fetcher, _, repo = build_test_service()
    service.match_resume_file(resume_file, location="Chicago, IL", limit=2)

    assert fetcher.calls == [("Software Engineer", "Chicago, IL")]
    assert repo.search_calls == [("Software Engineer with Python", 2)]


def test_api_upload_rejects_unsupported_file_type():
    client = TestClient(app)
    files = {"file": ("notes.txt", io.BytesIO(b"hello"), "text/plain")}
    response = client.post("/upload/", files=files)
    assert response.status_code == 400
    assert "Invalid file type" in response.json()["detail"]


def test_api_upload_rejects_oversized_file():
    client = TestClient(app)
    oversized = b"a" * (10 * 1024 * 1024 + 1)
    files = {"file": ("big_resume.pdf", io.BytesIO(oversized), "application/pdf")}
    response = client.post("/upload/", files=files)
    assert response.status_code == 413


def test_api_upload_success_with_mocked_service():
    mock_service, _, _, _, _, _ = build_test_service(
        search_results=[{"job_id": "1", "job_title": "Python Developer", "match_score": 88.5}]
    )
    app.dependency_overrides = {}
    original_getter = app.state.__dict__.get("matching_service")
    app.state.matching_service = mock_service

    try:
        client = TestClient(app)
        files = {"file": ("my_resume.pdf", io.BytesIO(b"%PDF-1.4 content"), "application/pdf")}
        response = client.post("/upload/", files=files)
    finally:
        if original_getter is not None:
            app.state.matching_service = original_getter
        else:
            app.state.__dict__.pop("matching_service", None)

    assert response.status_code == 200
    body = response.json()
    assert body["filename"] == "my_resume.pdf"
    assert len(body["matches"]) == 1
    assert body["matches"][0]["job_title"] == "Python Developer"


def test_api_upload_returns_422_when_parser_fails():
    failing_service, _, _, _, _, _ = build_test_service(parse_error=RuntimeError("Corrupt PDF"))
    app.state.matching_service = failing_service

    try:
        client = TestClient(app)
        files = {"file": ("bad.pdf", io.BytesIO(b"corrupt"), "application/pdf")}
        response = client.post("/upload/", files=files)
    finally:
        app.state.__dict__.pop("matching_service", None)

    assert response.status_code == 422


def test_in_memory_repository_skips_incomplete_job_records():
    repo = InMemoryJobRepository()
    embedder = FakeEmbeddingGenerator()
    count = repo.save_jobs(
        [{"job_id": "only-id"}, {"job_title": "No ID", "job_description": "Desc"}],
        embedder,
    )
    assert count == 0
    assert len(repo.saved_jobs) == 0