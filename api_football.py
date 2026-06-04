"""
Integração com API-Football (api-football.com)
Documentação: https://www.api-football.com/documentation-v3
"""
import os
import requests
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional


class FootballAPI:
    """Cliente para API-Football v3"""

    BASE_URL = "https://v3.football.api-sports.io"

    # IDs das principais ligas
    LEAGUES = {
        'brasileirao': 71,
        'premier_league': 39,
        'la_liga': 140,
        'serie_a': 135,
        'bundesliga': 78,
        'ligue_1': 61,
        'champions_league': 2,
        'europa_league': 3,
        'copa_libertadores': 13,
        'copa_sul_americana': 11,
        'world_cup': 1,
        'euro': 4
    }

    def __init__(self):
        self.api_key = os.getenv("API_FOOTBALL_KEY")
        if not self.api_key:
            raise ValueError("API_FOOTBALL_KEY não configurada")

        self.headers = {
            "x-apisports-key": self.api_key
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)

    def _get(self, endpoint: str, params: Dict = None) -> Dict:
        """Faz requisição GET com tratamento de erros"""
        try:
            response = self.session.get(
                f"{self.BASE_URL}/{endpoint}",
                params=params,
                timeout=30
            )
            response.raise_for_status()
            data = response.json()

            if data.get('errors'):
                print(f"⚠️ Erros na API: {data['errors']}")

            return data.get('response', [])

        except requests.exceptions.RequestException as e:
            print(f"❌ Erro na requisição: {e}")
            return []

    # ============ JOGOS ============

    def get_live_matches(self) -> List[Dict]:
        """Pega todos os jogos ao vivo"""
        return self._get("fixtures", {"live": "all"})

    def get_fixtures_by_date(self, date: str = None) -> List[Dict]:
        """Jogos de uma data específica (YYYY-MM-DD)"""
        if not date:
            date = datetime.now().strftime("%Y-%m-%d")
        return self._get("fixtures", {"date": date})

    def get_fixture_by_id(self, fixture_id: int) -> Dict:
        """Detalhes de um jogo específico"""
        result = self._get("fixtures", {"id": fixture_id})
        return result[0] if result else {}

    def get_head_to_head(self, team1_id: int, team2_id: int, last: int = 10) -> List[Dict]:
        """Histórico de confrontos diretos"""
        return self._get("fixtures/headtohead", {
            "h2h": f"{team1_id}-{team2_id}",
            "last": last
        })

    # ============ ESTATÍSTICAS ============

    def get_match_statistics(self, fixture_id: int) -> List[Dict]:
        """Estatísticas detalhadas de uma partida"""
        return self._get("fixtures/statistics", {"fixture": fixture_id})

    def get_match_events(self, fixture_id: int) -> List[Dict]:
        """Eventos do jogo (gols, cartões, substituições)"""
        return self._get("fixtures/events", {"fixture": fixture_id})

    def get_match_lineups(self, fixture_id: int) -> List[Dict]:
        """Escalações das equipes"""
        return self._get("fixtures/lineups", {"fixture": fixture_id})

    def get_match_player_stats(self, fixture_id: int) -> List[Dict]:
        """Estatísticas individuais dos jogadores na partida"""
        return self._get("fixtures/players", {"fixture": fixture_id})

    # ============ CLASSIFICAÇÃO ============

    def get_standings(self, league_id: int, season: int) -> List[Dict]:
        """Classificação do campeonato"""
        result = self._get("standings", {
            "league": league_id,
            "season": season
        })
        if result and result[0].get('league'):
            return result[0]['league'].get('standings', [[]])[0]
        return []

    # ============ JOGADORES ============

    def get_player_info(self, player_id: int) -> Dict:
        """Informações de um jogador"""
        result = self._get("players", {"id": player_id, "season": datetime.now().year})
        return result[0] if result else {}

    def get_top_scorers(self, league_id: int, season: int) -> List[Dict]:
        """Artilheiros do campeonato"""
        return self._get("players/topscorers", {
            "league": league_id,
            "season": season
        })

    def get_top_assists(self, league_id: int, season: int) -> List[Dict]:
        """Maiores assistentes"""
        return self._get("players/topassists", {
            "league": league_id,
            "season": season
        })

    # ============ TIMES ============

    def get_team_info(self, team_id: int) -> Dict:
        """Informações de um time"""
        result = self._get("teams", {"id": team_id})
        return result[0] if result else {}

    def get_team_statistics(self, team_id: int, league_id: int, season: int) -> Dict:
        """Estatísticas de um time no campeonato"""
        result = self._get("teams/statistics", {
            "team": team_id,
            "league": league_id,
            "season": season
        })
        return result[0] if result else {}

    def get_team_transfers(self, team_id: int) -> List[Dict]:
        """Transferências do time"""
        return self._get("transfers", {"team": team_id})

    # ============ PREVISÕES ============

    def get_predictions(self, fixture_id: int) -> List[Dict]:
        """Previsões de resultado (disponível para alguns jogos)"""
        return self._get("predictions", {"fixture": fixture_id})

    # ============ LIGAS ============

    def get_leagues(self) -> List[Dict]:
        """Lista todas as ligas disponíveis"""
        return self._get("leagues")

    def get_seasons(self) -> List[int]:
        """Temporadas disponíveis"""
        return self._get("leagues/seasons")


class TacticalAnalyzer:
    """Análise tática avançada de partidas"""

    STAT_LABELS = {
        'Shots on Goal': 'Chutes no gol',
        'Shots off Goal': 'Chutes fora',
        'Total Shots': 'Total de chutes',
        'Blocked Shots': 'Chutes bloqueados',
        'Shots insidebox': 'Chutes na área',
        'Shots outsidebox': 'Chutes fora da área',
        'Fouls': 'Faltas',
        'Corner Kicks': 'Escanteios',
        'Offsides': 'Impedimentos',
        'Ball Possession': 'Posse de bola',
        'Yellow Cards': 'Cartões amarelos',
        'Red Cards': 'Cartões vermelhos',
        'Goalkeeper Saves': 'Defesas do goleiro',
        'Total passes': 'Total de passes',
        'Passes accurate': 'Passes precisos',
        'Passes %': 'Precisão de passes',
        'expected_goals': 'xG (Gols esperados)'
    }

    def __init__(self):
        self.api = FootballAPI()

    def analyze_match(self, fixture_id: int) -> Dict:
        """
        Análise completa de uma partida
        Retorna dicionário com estatísticas e insights táticos
        """
        stats = self.api.get_match_statistics(fixture_id)
        events = self.api.get_match_events(fixture_id)
        lineups = self.api.get_match_lineups(fixture_id)

        analysis = {
            'fixture_id': fixture_id,
            'timestamp': datetime.now().isoformat(),
            'teams': {},
            'comparison': {},
            'tactical_insights': [],
            'key_moments': [],
            'formation_analysis': {}
        }

        # Processar estatísticas
        for team_stats in stats:
            team_name = team_stats['team']['name']
            team_logo = team_stats['team']['logo']

            stats_dict = {}
            for stat in team_stats['statistics']:
                label = self.STAT_LABELS.get(stat['type'], stat['type'])
                stats_dict[label] = stat['value']

            analysis['teams'][team_name] = {
                'logo': team_logo,
                'statistics': stats_dict
            }

        # Comparar times
        teams = list(analysis['teams'].keys())
        if len(teams) == 2:
            self._generate_comparison(analysis, teams)
            self._generate_tactical_insights(analysis, teams)

        # Eventos importantes
        for event in events:
            if event['type'] in ['Goal', 'Card', 'subst']:
                analysis['key_moments'].append({
                    'time': event['time']['elapsed'],
                    'team': event['team']['name'],
                    'player': event['player']['name'],
                    'type': event['type'],
                    'detail': event.get('detail', '')
                })

        # Análise de formações
        for lineup in lineups:
            team_name = lineup['team']['name']
            formation = lineup.get('formation', 'Desconhecida')
            analysis['formation_analysis'][team_name] = {
                'formation': formation,
                'coach': lineup.get('coach', {}).get('name', 'Desconhecido'),
                'startXI': len(lineup.get('startXI', []))
            }

        return analysis

    def _generate_comparison(self, analysis: Dict, teams: List[str]):
        """Gera comparação lado a lado"""
        stats1 = analysis['teams'][teams[0]]['statistics']
        stats2 = analysis['teams'][teams[1]]['statistics']

        comparison = {}
        all_keys = set(stats1.keys()) | set(stats2.keys())

        for key in all_keys:
            val1 = stats1.get(key, 'N/A')
            val2 = stats2.get(key, 'N/A')

            # Determinar vencedor da estatística
            winner = None
            if val1 != 'N/A' and val2 != 'N/A':
                try:
                    # Para posse de bola, remover %
                    v1 = float(str(val1).replace('%', ''))
                    v2 = float(str(val2).replace('%', ''))
                    if v1 > v2:
                        winner = teams[0]
                    elif v2 > v1:
                        winner = teams[1]
                except:
                    pass

            comparison[key] = {
                teams[0]: val1,
                teams[1]: val2,
                'winner': winner
            }

        analysis['comparison'] = comparison

    def _generate_tactical_insights(self, analysis: Dict, teams: List[str]):
        """Gera insights táticos automáticos"""
        insights = []
        stats1 = analysis['teams'][teams[0]]['statistics']
        stats2 = analysis['teams'][teams[1]]['statistics']

        # Posse de bola
        pos1 = stats1.get('Posse de bola', '0%')
        pos2 = stats2.get('Posse de bola', '0%')
        try:
            p1 = int(str(pos1).replace('%', ''))
            p2 = int(str(pos2).replace('%', ''))

            if abs(p1 - p2) > 20:
                dominant = teams[0] if p1 > p2 else teams[1]
                insights.append(
                    f"🎯 **Domínio de posse**: {dominant} controla {max(p1,p2)}% da bola, "
                    f"indicando jogo de construção lenta e passes curtos."
                )
            elif abs(p1 - p2) < 5:
                insights.append(
                    f"⚖️ **Equilíbrio tático**: Posse dividida ({p1}% vs {p2}%), "
                    f"jogo disputado no meio-campo."
                )
        except:
            pass

        # Chutes
        shots1 = stats1.get('Total de chutes', 0) or 0
        shots2 = stats2.get('Total de chutes', 0) or 0

        if shots1 and shots2:
            if shots1 > shots2 * 2:
                insights.append(
                    f"🔥 **Pressão ofensiva**: {teams[0]} chutou {shots1}x vs {shots2}x, "
                    f"dominando ofensivamente mas pode ter problema de eficiência."
                )
            elif shots2 > shots1 * 2:
                insights.append(
                    f"🔥 **Pressão ofensiva**: {teams[1]} chutou {shots2}x vs {shots1}x, "
                    f"dominando ofensivamente mas pode ter problema de eficiência."
                )

        # Cartões
        cards1 = (stats1.get('Cartões amarelos', 0) or 0) + (stats1.get('Cartões vermelhos', 0) or 0) * 2
        cards2 = (stats2.get('Cartões amarelos', 0) or 0) + (stats2.get('Cartões vermelhos', 0) or 0) * 2

        if cards1 > cards2 + 2:
            insights.append(
                f"⚠️ **Falta de disciplina**: {teams[0]} com mais cartões, "
                f"pode estar sendo pressionado defensivamente."
            )
        elif cards2 > cards1 + 2:
            insights.append(
                f"⚠️ **Falta de disciplina**: {teams[1]} com mais cartões, "
                f"pode estar sendo pressionado defensivamente."
            )

        # Passes
        pass1 = stats1.get('Precisão de passes', '0%')
        pass2 = stats2.get('Precisão de passes', '0%')
        try:
            pa1 = int(str(pass1).replace('%', ''))
            pa2 = int(str(pass2).replace('%', ''))

            if pa1 > pa2 + 10:
                insights.append(
                    f"🎪 **Superioridade técnica**: {teams[0]} com {pa1}% de passes certos, "
                    f"melhor circulação e controle do jogo."
                )
            elif pa2 > pa1 + 10:
                insights.append(
                    f"🎪 **Superioridade técnica**: {teams[1]} com {pa2}% de passes certos, "
                    f"melhor circulação e controle do jogo."
                )
        except:
            pass

        analysis['tactical_insights'] = insights


if __name__ == "__main__":
    # Teste
    api = FootballAPI()
    live = api.get_live_matches()
    print(f"Jogos ao vivo: {len(live)}")
    if live:
        print(f"Primeiro jogo: {live[0]['teams']['home']['name']} vs {live[0]['teams']['away']['name']}")
