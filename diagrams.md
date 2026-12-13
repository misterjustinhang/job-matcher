# UML class diagram
```mermaid
classDiagram
    direction TB

    class ResumeParser {
        <<interface>>
        +parse(file_path: Path) str
    }

    class QueryExtractor {
        <<interface>>
        +extract_query(resume_text: str) str
    }

    class JobFetcher {
        <<interface>>
        +fetch_jobs(query: str, location: str) list~dict~
    }

    class EmbeddingGenerator {
        <<interface>>
        +embed(text: str) list~float~
    }

    class JobRepository {
        <<interface>>
        +save_jobs(jobs: list~dict~, embedding_generator: EmbeddingGenerator) int
        +search_matching_jobs(query_text: str, embedding_generator: EmbeddingGenerator, limit: int) list~dict~
    }

    class DefaultFileResumeParser {
        +parse(file_path: Path) str
    }

    class DisciplineFuzzyQueryExtractor {
        -dict~str, str~ disciplines
        -list~str~ noise_words
        -int header_threshold
        -int global_threshold
        +clean_text(text: str) str
        +extract_query(resume_text: str) str
    }

    class JSearchJobFetcher {
        -str api_key
        -str base_url
        -int num_pages
        -int timeout
        +fetch_jobs(query: str, location: str) list~dict~
    }

    class SentenceTransformerEmbeddingGenerator {
        -str model_name
        -Any _model
        +embed(text: str) list~float~
    }

    class PgVectorJobRepository {
        -Callable _connection_factory
        +save_jobs(jobs: list~dict~, embedding_generator: EmbeddingGenerator) int
        +search_matching_jobs(query_text: str, embedding_generator: EmbeddingGenerator, limit: int) list~dict~
    }

    class JobMatchingService {
        -ResumeParser resume_parser
        -QueryExtractor query_extractor
        -JobFetcher job_fetcher
        -EmbeddingGenerator embedding_generator
        -JobRepository job_repository
        -str default_location
        -int default_limit
        +match_resume_file(file_path: Path, location: str, limit: int) dict
    }

    class FastAPIRouter {
        -Path UPLOAD_DIR
        -int MAX_FILE_SIZE
        +upload_file(file: UploadFile) dict
    }

    class FakeEmbeddingGenerator {
        -list~float~ vector
        +embed(text: str) list~float~
    }

    class MockJobFetcher {
        -list~dict~ jobs
        +fetch_jobs(query: str, location: str) list~dict~
    }

    ResumeParser <|.. DefaultFileResumeParser : implements
    QueryExtractor <|.. DisciplineFuzzyQueryExtractor : implements
    JobFetcher <|.. JSearchJobFetcher : implements
    EmbeddingGenerator <|.. SentenceTransformerEmbeddingGenerator : implements
    EmbeddingGenerator <|.. FakeEmbeddingGenerator : implements
    JobFetcher <|.. MockJobFetcher : implements
    JobRepository <|.. PgVectorJobRepository : implements

    JobMatchingService o-- ResumeParser : uses
    JobMatchingService o-- QueryExtractor : uses
    JobMatchingService o-- JobFetcher : uses
    JobMatchingService o-- EmbeddingGenerator : uses
    JobMatchingService o-- JobRepository : uses

    FastAPIRouter --> JobMatchingService : delegates to
    PgVectorJobRepository ..> EmbeddingGenerator : embeds jobs/queries with
```


# UML sequence diagram
```mermaid
sequenceDiagram
    autonumber
    actor User
    participant UI as Frontend (App / ResumeUploader)
    participant API as FastAPI (/upload/)
    participant Svc as JobMatchingService
    participant Parser as ResumeParser
    participant Extractor as QueryExtractor
    participant Fetcher as JobFetcher
    participant Embedder as EmbeddingGenerator
    participant Repo as JobRepository

    User->>UI: Select/drop PDF or DOCX & click Find Matching Jobs
    UI->>API: POST /upload/ (multipart file)
    API->>API: Validate MIME type, filename & size (<= 10MB)
    API->>API: Save file to uploads/
    API->>Svc: match_resume_file(file_path)

    Svc->>Parser: parse(file_path)
    Parser-->>Svc: resume_text

    Svc->>Extractor: extract_query(resume_text)
    Extractor-->>Svc: dynamic_query

    Svc->>Fetcher: fetch_jobs(query=dynamic_query, location)
    Fetcher-->>Svc: raw_jobs

    Svc->>Repo: save_jobs(raw_jobs, embedder)
    loop For each unique valid job
        Repo->>Embedder: embed(job_text)
        Embedder-->>Repo: job_vector
    end
    Repo-->>Svc: saved_count

    Svc->>Repo: search_matching_jobs(resume_text, embedder, limit=5)
    Repo->>Embedder: embed(resume_text)
    Embedder-->>Repo: resume_vector
    Repo-->>Svc: matched_jobs

    Svc-->>API: {resume_text, query, matches}
    API-->>UI: 200 OK {filename, message, matches}
    UI-->>User: Render matched job cards & scores
```