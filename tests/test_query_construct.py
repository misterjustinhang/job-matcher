from queryConstruct import DisciplineFuzzyQueryExtractor


def test_clean_text_removes_noise_and_extra_whitespace():
    extractor = DisciplineFuzzyQueryExtractor()
    raw = "Bachelor   of  Science  in   Computer Science   with   honors"
    cleaned = extractor.clean_text(raw)
    assert "bachelor" not in cleaned
    assert "science" not in cleaned
    assert "computer" in cleaned


def test_extract_query_high_confidence_header_match():
    extractor = DisciplineFuzzyQueryExtractor()
    resume = "Jane Doe\nComputer Science\nExperienced Python developer"
    assert extractor.extract_query(resume) == "Software Engineer"


def test_extract_query_global_match_when_not_in_header():
    extractor = DisciplineFuzzyQueryExtractor()
    lines = ["Jane Doe", "St. Louis, MO", "Experienced intern"] + ["Project work"] * 16
    lines.append("Data analytics and SQL reporting")
    resume = "\n".join(lines)
    assert extractor.extract_query(resume) == "Data Analyst"


def test_extract_query_fallback_when_unmatched():
    extractor = DisciplineFuzzyQueryExtractor()
    resume = "zzzz qqqq xxxx"
    assert extractor.extract_query(resume) == "Entry Level"


def test_custom_discipline_mapping_ocp_extension():
    custom_map = {"basket weaving": "Master Weaver"}
    extractor = DisciplineFuzzyQueryExtractor(disciplines=custom_map, header_threshold=70)
    assert extractor.extract_query("Basket Weaving") == "Master Weaver"


def test_empty_resume_returns_fallback():
    extractor = DisciplineFuzzyQueryExtractor()
    assert extractor.extract_query("") == "Entry Level"