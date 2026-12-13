import re
from rapidfuzz import fuzz, process

from interfaces import QueryExtractor

DEFAULT_DISCIPLINES: dict[str, str] = {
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
    "human resource management": "HR Coordinator",
    "human resources": "Human Resources Generalist",
    "management information systems": "Systems Analyst",
    "healthcare administration": "Healthcare Administrator",
    # --- Technology, Data & Engineering ---
    "computer science": "Software Engineer",
    "software engineering": "Software Engineer",
    "computer information systems": "Systems Analyst",
    "cybersecurity": "Cybersecurity Analyst",
    "cybersecurity engineering": "Cybersecurity Engineer",
    "data analytics": "Data Analyst",
    "data science": "Data Scientist",
    "information technology": "IT Support Specialist",
    "civil engineering": "Civil Engineer",
    "computer engineering": "Computer Engineer",
    "electrical engineering": "Electrical Engineer",
    "mechanical engineering": "Mechanical Engineer",
    "industrial engineering": "Industrial Engineer",
    "mechatronics": "Mechatronics Engineer",
    "construction management": "Construction Project Manager",
    "surveying and geomatics": "Land Surveyor",
    # --- Sciences & Healthcare ---
    "biological sciences": "Biological Research Assistant",
    "biology": "Laboratory Technician",
    "biochemistry": "Biochemist",
    "chemistry": "Chemists",
    "environmental sciences": "Environmental Scientist",
    "environmental health": "Environmental Health Specialist",
    "exercise science": "Exercise Physiologist",
    "kinesiology": "Wellness Coordinator",
    "mathematics": "Junior Data Analyst",
    "actuarial science": "Actuarial Analyst",
    "statistics": "Statistical Analyst",
    "nursing": "Registered Nurse",
    "public health": "Public Health Analyst",
    "nutrition": "Nutritionist",
    "dietetics": "Clinical Dietitian",
    "pharmacy": "Pharmacy Associate",
    "pharmaceutical sciences": "Pharmaceutical Researcher",
    # --- Humanities, Arts & Social Sciences ---
    "anthropology": "Research Assistant",
    "applied communication": "Communications Specialist",
    "corporate communication": "Corporate Communications Coordinator",
    "public relations": "Public Relations Specialist",
    "art": "Graphic Designer",
    "art studio": "Visual Artist",
    "graphic design": "Graphic Designer",
    "english": "Content Writer",
    "technical writing": "Technical Writer",
    "history": "Archivist",
    "philosophy": "Policy Analyst",
    "political science": "Political Campaign Coordinator",
    "international studies": "International Affairs Analyst",
    "psychology": "HR Specialist",
    "clinical psychology": "Mental Health Technician",
    "industrial organizational psychology": "HR Analyst",
    "sociology": "Social Researcher",
    "social work": "Social Worker",
    "criminal justice": "Criminal Justice Specialist",
    "geography": "GIS Analyst",
    "theater": "Production Assistant",
    "music": "Music Instructor",
    # --- Education & Leadership ---
    "curriculum and instruction": "Instructional Designer",
    "special education": "Special Education Teacher",
    "early childhood education": "Preschool Teacher",
    "educational administration": "Education Administrator",
    "higher education": "Academic Advisor",
    "teacher leader": "Instructional Coach",
}

DEFAULT_NOISE_WORDS = [
    "undergrad",
    "grad",
    "graduate",
    "online",
    "doc",
    "doctorate",
    "certificate",
    "certification",
    "minor",
    "major",
    "bachelor",
    "master",
    "science",
    "arts",
    "of",
    "in",
    "and",
    "the",
    "with",
]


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

    def clean_text(self, text: str) -> str:
        cleaned = self._noise_pattern.sub("", text.lower())
        return re.sub(r"\s+", " ", cleaned).strip()

    def extract_query(self, resume_text: str) -> str:
        cleaned_resume = self.clean_text(resume_text)
        lines = [line.strip() for line in cleaned_resume.split("\n") if line.strip()]

        best_overall_match = "Entry Level Professional"
        highest_score = 0

        for line in lines[:15]:
            match_result = process.extractOne(
                line,
                list(self.disciplines.keys()),
                scorer=fuzz.partial_ratio,
            )
            if match_result:
                matched_key, score, _ = match_result
                if score > highest_score:
                    highest_score = score
                    best_overall_match = self.disciplines[matched_key]

        if highest_score >= self.header_threshold:
            return best_overall_match

        global_match = process.extractOne(
            cleaned_resume,
            list(self.disciplines.keys()),
            scorer=fuzz.token_set_ratio,
        )
        if global_match:
            matched_key, score, _ = global_match
            if score > self.global_threshold:
                return self.disciplines[matched_key]

        return "Entry Level"