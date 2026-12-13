from pathlib import Path
from typing import Any

from interfaces import (
    EmbeddingGenerator,
    JobFetcher,
    JobRepository,
    QueryExtractor,
    ResumeParser,
)


class JobMatchingService:
    def __init__(
        self,
        resume_parser: ResumeParser,
        query_extractor: QueryExtractor,
        job_fetcher: JobFetcher,
        embedding_generator: EmbeddingGenerator,
        job_repository: JobRepository,
        default_location: str = "United States",
        default_limit: int = 5,
    ):
        self.resume_parser = resume_parser
        self.query_extractor = query_extractor
        self.job_fetcher = job_fetcher
        self.embedding_generator = embedding_generator
        self.job_repository = job_repository
        self.default_location = default_location
        self.default_limit = default_limit

    def match_resume_file(
        self,
        file_path: Path,
        location: str | None = None,
        limit: int | None = None,
    ) -> dict[str, Any]:
        resume_text = self.resume_parser.parse(file_path)
        dynamic_query = self.query_extractor.extract_query(resume_text)
        raw_jobs = self.job_fetcher.fetch_jobs(
            query=dynamic_query,
            location=location or self.default_location,
        )
        self.job_repository.save_jobs(raw_jobs, self.embedding_generator)
        matched_jobs = self.job_repository.search_matching_jobs(
            query_text=resume_text,
            embedding_generator=self.embedding_generator,
            limit=limit if limit is not None else self.default_limit,
        )
        return {
            "resume_text": resume_text,
            "query": dynamic_query,
            "matches": matched_jobs,
        }