# file for testing mock and fake implementations of modules.
from pathlib import Path
from typing import Any

import pytest

from interfaces import (
    EmbeddingGenerator,
    JobFetcher,
    JobRepository,
    QueryExtractor,
    ResumeParser,
)


class FakeEmbeddingGenerator(EmbeddingGenerator):
    """Deterministic fake embedding generator that avoids loading SentenceTransformer."""

    def __init__(self, vector: list[float] | None = None):
        self.vector = vector if vector is not None else [0.1, 0.2, 0.3, 0.4]
        self.calls: list[str] = []

    def embed(self, text: str) -> list[float]:
        if not text or not text.strip():
            raise ValueError("Cannot generate embedding from empty text.")
        self.calls.append(text)
        return list(self.vector)


class MockJobFetcher(JobFetcher):
    """Mock job fetcher returning canned job postings without calling JSearch."""

    def __init__(self, jobs: list[dict[str, Any]] | None = None, should_raise: Exception | None = None):
        self.jobs = jobs if jobs is not None else []
        self.should_raise = should_raise
        self.calls: list[tuple[str, str]] = []

    def fetch_jobs(self, query: str, location: str = "United States") -> list[dict[str, Any]]:
        self.calls.append((query, location))
        if self.should_raise:
            raise self.should_raise
        return list(self.jobs)


class InMemoryJobRepository(JobRepository):
    """In-memory fake repository simulating DB saves, deduplication, and search."""

    def __init__(self):
        self.saved_jobs: dict[str, dict[str, Any]] = {}
        self.search_results: list[dict[str, Any]] = []
        self.save_calls: int = 0
        self.search_calls: list[tuple[str, int]] = []

    def save_jobs(self, jobs: list[dict[str, Any]], embedding_generator: EmbeddingGenerator) -> int:
        self.save_calls += 1
        saved = 0
        for job in jobs:
            if not isinstance(job, dict):
                continue
            job_id = job.get("job_id")
            title = job.get("job_title")
            desc = job.get("job_description")
            if not job_id or not title or not desc:
                continue
            vec = embedding_generator.embed(f"{title}\n{desc}")
            self.saved_jobs[job_id] = {**job, "embedding": vec}
            saved += 1
        return saved

    def search_matching_jobs(
        self,
        query_text: str,
        embedding_generator: EmbeddingGenerator,
        limit: int = 5,
    ) -> list[dict[str, Any]]:
        if not query_text or not query_text.strip():
            raise ValueError("Resume text cannot be empty.")
        self.search_calls.append((query_text, limit))
        _ = embedding_generator.embed(query_text)
        return self.search_results[:limit]


class FakeResumeParser(ResumeParser):
    def __init__(self, text: str = "", error: Exception | None = None):
        self.text = text
        self.error = error
        self.parsed_paths: list[Path] = []

    def parse(self, file_path: Path) -> str:
        self.parsed_paths.append(file_path)
        if self.error:
            raise self.error
        return self.text


class FakeQueryExtractor(QueryExtractor):
    def __init__(self, query: str = "Software Engineer"):
        self.query = query
        self.seen_texts: list[str] = []

    def extract_query(self, resume_text: str) -> str:
        self.seen_texts.append(resume_text)
        return self.query


@pytest.fixture
def sample_jobs() -> list[dict[str, Any]]:
    return [
        {
            "job_id": "job-1",
            "job_title": "Junior Backend Engineer",
            "job_description": "Python, FastAPI, SQL, Docker",
            "job_city": "St. Louis",
            "job_state": "MO",
            "job_country": "US",
            "employer_name": "Acme Corp",
        },
        {
            "job_id": "job-2",
            "job_title": "Data Scientist",
            "job_description": "PyTorch, embeddings, NLP, statistics",
            "job_city": "Chicago",
            "job_state": "IL",
            "job_country": "US",
            "employer_name": "Globex",
        },
    ]