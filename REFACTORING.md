# Which SOLID principles?
I chose the Open/Closed Principle and Dependency Inversion Principle to refactor or adjust my original code too.

# Why those?
I chose the Open/Closed principle because modifying my current code so that I can use different jobs APIs (and having code that construct queries for those APIs) or use different embedding models would require me to change my existing code and would also be a hassle to do in my code's current state.

Next, I chose the Dependency Inversion Principle because a lot of my backend code (especially the apiEndpoints module) depends on each other and they don't depend on abstractions (interfaces) which made this a natural pick to refactor my code towards. 

# Implementation/Snippets
In order to refactor my code to adhere to the Open/Closed principle and Dependency Inversion Principle, I had to add additional files. One called interfaces.py for the project (specially for Dependency Inversion Principle) and matcherService.py (let project be able to be test with mock services and allow apiEndpoints to focus on mostly file handling and HTTP requests). To make it more easy to show how I refactored my code I have provided the following 3 code snippets.

# Snippet 1- queryConstruct.py
By making the disciplines and noise words as attributes of a class, now very easy to manipulate what list of disciplines or noise words I wish to use instead of manipulating the same hard-coded list or code to do so (Open/Closed Principle).

Before-
```
DISCIPLINES = {
    # --- Business, Finance & Accounting ---
    "accountancy": "Staff Accountant",
    "accounting": "Staff Accountant",
    "taxation": "Tax Associate",
    "business administration": "Business Analyst",
    "business analytics": "Business Analyst",
    "finance": "Financial Analyst",
    "economics": "Economic Analyst",
    "marketing": "Marketing Coordinator",
    "marketing analytics": "Marketing Data Analyst",
    "management": "Management Trainee",
    "entrepreneurship": "Business Development Associate",
    "supply chain management": "Supply Chain Analyst",
    "project management": "Project Coordinator",
    ...
```

After-
```
class DisciplineFuzzyQueryExtractor(QueryExtractor):
    def __init__(
        self,
        disciplines: dict[str, str] | None = None,
        noise_words: list[str] | None = None,
        header_threshold: int = 80,
        global_threshold: int = 65,
    ):
        self.disciplines = disciplines if disciplines is not None else DEFAULT_DISCIPLINES
        self.noise_words = noise_words if noise_words is not None else DEFAULT_NOISE_WORDS
        self.header_threshold = header_threshold
        self.global_threshold = global_threshold
        self._noise_pattern = re.compile(
            r"\b(" + "|".join(re.escape(w) for w in self.noise_words) + r")\b"
        )
```

# Snippet 2- jobCall.py
Now by wrapping my jobs APIs around the Job Fetcher interfaces in interfaces.py (instead of hardcoding a function for each different job APIs), it makes it more easier to test (can now pass in fake session or API keys), and easier to create code for new APIs if I chose to do so.

Before-
```
def fetch_jobs_from_jsearch(query: str, location: str = "United States"):
    url = "https://jsearch.p.rapidapi.com/search-v2"

    rapid_api_key = os.getenv("RAPID_API_KEY")

    if not rapid_api_key:
        print("ERROR: RAPID_API_KEY is missing.")
        return []

    full_query = f"{query} in {location}" # constructed from what is given in main.py

    querystring = {
        "query": full_query,
        "page": "1",
        "num_pages": 5, # Get 50 jobs
        "country": "us"
    }

    headers = {
        "x-rapidapi-host": "jsearch.p.rapidapi.com",
        "x-rapidapi-key": rapid_api_key
    }
    ...
```

After-
```
class JSearchJobFetcher(JobFetcher):
    def __init__(
        self,
        api_key: str | None = None,
        base_url: str = "https://jsearch.p.rapidapi.com/search-v2",
        num_pages: int = 5,
        timeout: int = 30,
    ):
        self.api_key = api_key if api_key is not None else os.getenv("RAPID_API_KEY")
        self.base_url = base_url
        self.num_pages = num_pages
        self.timeout = timeout

    def fetch_jobs(self, query: str, location: str = "United States") -> list[dict[str, Any]]:
        ...
 ```       

 # Snippet 3- embeddingModel.py
This most crucial part of this refactor is that the embedding model now longer is loaded at import time which makes embeddingModel module much faster.

Before-
```
import hashlib
from sentence_transformers import SentenceTransformer
from psycopg2.extras import Json

from database import get_db_connection

MODEL_NAME = "all-MiniLM-L6-v2"

# Load model 
model = SentenceTransformer(MODEL_NAME)
```

After-
 ```
import hashlib
from typing import Any, Callable

from psycopg2.extras import RealDictCursor

from database import get_db_connection
from interfaces import EmbeddingGenerator, JobRepository

DEFAULT_MODEL_NAME = "all-MiniLM-L6-v2"


class SentenceTransformerEmbeddingGenerator(EmbeddingGenerator):
    def __init__(self, model_name: str = DEFAULT_MODEL_NAME, model: Any = None):
        self.model_name = model_name
        self._model = model

    def _get_model(self) -> Any:
        if self._model is None:
            from sentence_transformers import SentenceTransformer

            self._model = SentenceTransformer(self.model_name)
        return self._model

    def embed(self, text: str) -> list[float]:
        if not text or not text.strip():
            raise ValueError("Cannot generate embedding from empty text.")

        model = self._get_model()
        embedding = model.encode(text, normalize_embeddings=True)
        return embedding.tolist()
```