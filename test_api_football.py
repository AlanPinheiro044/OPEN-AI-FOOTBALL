import pytest
from src.api_football import FootballAPI, TacticalAnalyzer


def test_football_api_init_without_key():
    """Deve falhar sem API key"""
    import os
    original = os.environ.get('API_FOOTBALL_KEY')
    if 'API_FOOTBALL_KEY' in os.environ:
        del os.environ['API_FOOTBALL_KEY']

    with pytest.raises(ValueError):
        FootballAPI()

    if original:
        os.environ['API_FOOTBALL_KEY'] = original


def test_tactical_analyzer_structure():
    """Análise deve ter estrutura correta"""
    analyzer = TacticalAnalyzer()

    # Mock de dados
    analysis = {
        'teams': {
            'Time A': {'logo': 'logo_a.png', 'statistics': {'Posse de bola': '60%', 'Total de chutes': 15, 'Faltas': 10}},
            'Time B': {'logo': 'logo_b.png', 'statistics': {'Posse de bola': '40%', 'Total de chutes': 8, 'Faltas': 15}}
        },
        'comparison': {},
        'tactical_insights': [],
        'key_moments': [],
        'formation_analysis': {}
    }

    analyzer._generate_comparison(analysis, ['Time A', 'Time B'])
    analyzer._generate_tactical_insights(analysis, ['Time A', 'Time B'])

    assert 'comparison' in analysis
    assert len(analysis['tactical_insights']) > 0


def test_stat_labels():
    """Labels devem estar traduzidos"""
    analyzer = TacticalAnalyzer()
    assert 'Posse de bola' in analyzer.STAT_LABELS.values()
    assert 'Chutes no gol' in analyzer.STAT_LABELS.values()
