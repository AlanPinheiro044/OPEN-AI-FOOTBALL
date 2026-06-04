import pytest
from src.llm_engine import FootballAI


def test_football_ai_init():
    """Deve inicializar corretamente"""
    ai = FootballAI()
    assert ai.model == "gpt-4o-mini"
    assert ai.SYSTEM_PROMPT is not None


def test_ask_returns_string():
    """Deve retornar string"""
    ai = FootballAI()
    response = ai.ask("Teste")
    assert isinstance(response, str)
    assert len(response) > 0


def test_predict_match():
    """Previsão deve retornar análise"""
    ai = FootballAI()
    response = ai.predict_match("Time A", "Time B")
    assert isinstance(response, str)
    assert len(response) > 0
