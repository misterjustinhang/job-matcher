from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any


class ResumeParser(ABC):
    @abstractmethod
    def parse(self, file_path: Path) -> str:
        """Extract plain text from a resume file."""


class QueryExtractor(ABC):
    @abstractmethod
    def extract_query(self, resume_text: str) -> str:
        """Derive a job search query string from resume text."""


class JobFetcher(ABC):
    @abstractmethod
    def fetch_jobs(self, query: str, location: str = "United States") -> list[dict[str, Any]]:
        """Retrieve raw job postings for a query and location."""


class EmbeddingGenerator(ABC):
    @abstractmethod
    def embed(self, text: str) -> list[float]:
        """Generate a normalized vector embedding for text."""


class JobRepository(ABC):
    @abstractmethod
    def save_jobs(self, jobs: list[dict[str, Any]], embedding_generator: EmbeddingGenerator) -> int:
        """Persist unique jobs and their embeddings; return count saved."""

    @abstractmethod
    def search_matching_jobs(
        self,
        query_text: str,
        embedding_generator: EmbeddingGenerator,
        limit: int = 5,
    ) -> list[dict[str, Any]]:
        """Return top matching jobs with similarity scores."""