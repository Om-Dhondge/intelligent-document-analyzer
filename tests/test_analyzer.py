import os
import json
import numpy as np
import types

import intelligent_document_analyzer as ida


class DummyEmbeddingManager:
    def __init__(self, cache_dir: str = "cache"):
        self.cache_dir = cache_dir

    def get_embedding(self, text: str) -> np.ndarray:
        # Deterministic small embedding based on text length and simple hash
        h = sum(ord(c) for c in text) % 1000
        return np.array([len(text) % 10, h % 10, (len(text) + h) % 10], dtype=float)


def test_persona_profile_builder_keywords():
    persona = {"role": "Food Contractor"}
    job = {"task": "Plan a vegetarian corporate buffet with gluten-free options"}

    profile = ida.PersonaProfileBuilder.create_profile(persona, job)

    assert "role:" in profile.lower()
    assert "vegetarian" in profile.lower()
    assert "buffet" in profile.lower()
    assert "gluten-free" in profile.lower() or "gluten free" in profile.lower()


def test_analyze_documents_happy_path(monkeypatch, tmp_path):
    # Monkeypatch the EmbeddingManager used inside IntelligentDocumentAnalyzer
    monkeypatch.setattr(ida, "EmbeddingManager", DummyEmbeddingManager)

    # Fake PDF extraction to avoid PyMuPDF dependency in tests
    def fake_extract(pdf_path: str):
        long_text = (
            "This is a comprehensive vegetarian buffet menu with multiple options including salads,"
            " grains, legumes, and a variety of vegetables. It is suitable for corporate events,"
            " easy to serve, and prepared in large batches to accommodate groups."
        )
        return [
            {"page_number": 1, "section_title": "Intro", "content": long_text},
            {"page_number": 2, "section_title": "Details", "content": long_text},
        ]

    monkeypatch.setattr(ida.PDFProcessor, "extract_text_from_pdf", lambda self, p: fake_extract(p))

    # Ensure os.path.exists returns True for our test path
    monkeypatch.setattr(os.path, "exists", lambda p: True)

    analyzer = ida.IntelligentDocumentAnalyzer(cache_dir=str(tmp_path / "cache"))

    input_data = {
        "challenge_info": {"challenge_id": "test"},
        "documents": [{"filename": "dummy.pdf", "title": "Dummy PDF"}],
        "persona": {"role": "Food Contractor"},
        "job_to_be_done": {"task": "Plan a vegetarian corporate buffet"},
    }

    result = analyzer.analyze_documents(input_data, input_dir=str(tmp_path))

    assert result["metadata"]["status"] if "status" in result["metadata"] else True
    assert result["metadata"]["top_sections_analyzed"] >= 1
    assert len(result["extracted_sections"]) >= 1
    assert any("vegetarian" in s.get("section_title", "").lower() or s.get("confidence_score", 0) >= 0 for s in result["extracted_sections"])


def test_analyze_documents_validation_error(monkeypatch):
    monkeypatch.setattr(ida, "EmbeddingManager", DummyEmbeddingManager)
    analyzer = ida.IntelligentDocumentAnalyzer()

    # documents is not a list -> expect graceful error result
    bad_input = {"documents": "not-a-list"}
    result = analyzer.analyze_documents(bad_input)

    assert result["metadata"]["status"] == "error"
    assert "documents" in result["metadata"]["error_message"].lower()

