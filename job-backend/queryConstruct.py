from rapidfuzz import process, fuzz
import re

# Dictionary mapping academic fields to JSearch-friendly queries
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
    "teacher leader": "Instructional Coach"
}

def clean_resume_text(text: str) -> str:
    # Removes noise words (degree levels, formats, filler) to isolate core subjects.
    text_lower = text.lower()
    
    # Remove common academic noise words found in university catalogs/resumes
    noise_words = [
        "undergrad", "grad", "graduate", "online", "doc", "doctorate", 
        "certificate", "certification", "minor", "major", "bachelor", 
        "master", "science", "arts", "of", "in", "and", "the", "with"
    ]
    
    # Use regex to strip standalone noise words
    pattern = r'\b(' + '|'.join(noise_words) + r')\b'
    cleaned = re.sub(pattern, '', text_lower)
    
    # Clean up extra whitespace
    return re.sub(r'\s+', ' ', cleaned).strip()

def extract_search_query_from_resume(resume_text: str) -> str:
    
    # Fuzzy matches the cleaned resume text against the discipline list 
    # to output a precise, broad-spectrum JSearch query.
    
    cleaned_resume = clean_resume_text(resume_text)
    
    # Search line by line or phrase by phrase for high-confidence matches
    lines = [line.strip() for line in cleaned_resume.split("\n") if line.strip()]
    
    best_overall_match = "Entry Level Professional"
    highest_score = 0
    
    for line in lines[:15]: # Scan header and summary area first
        match_result = process.extractOne(
            line, 
            list(DISCIPLINES.keys()), 
            scorer=fuzz.partial_ratio
        )
        if match_result:
            matched_key, score, _ = match_result
            if score > highest_score:
                highest_score = score
                best_overall_match = DISCIPLINES[matched_key]

    # If high confidence found in the header, return it
    if highest_score >= 80:
        return best_overall_match

    # If can't find something in header, scan the entire document text against the keys
    global_match = process.extractOne(
        cleaned_resume, 
        list(DISCIPLINES.keys()), 
        scorer=fuzz.token_set_ratio
    )
    
    if global_match:
        matched_key, score, _ = global_match
        if score > 65:
            return DISCIPLINES[matched_key]

    # Ultimate fallback if text is sparse or completely unmatched
    return "Entry Level"