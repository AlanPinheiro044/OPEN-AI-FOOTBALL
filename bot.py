"""
Interface do bot - CLI e funções principais
"""
import json
import os
import sys
from llm_engine import FootballAI
from api_football import FootballAPI, TacticalAnalyzer


class FutebolBot:
    """Bot interativo de futebol"""

    def __init__(self):
        self.ai = FootballAI()
        self.api = None
        self.analyzer = None

        try:
            self.api = FootballAPI()
            self.analyzer = TacticalAnalyzer()
        except ValueError:
            print("⚠️ API-Football não configurada. Funcionalidades limitadas.")

    def show_menu(self):
        print("""
╔═══════════════════════════════════════════╗
║           ⚽ FUTEBOL AI v1.0              ║
╠═══════════════════════════════════════════╣
║  1. 🏟️  Analisar jogo ao vivo             ║
║  2. 📊 Estatísticas de partida            ║
║  3. 🔮 Prever resultado                   ║
║  4. 👤 Scouting de jogador                ║
║  5. 🧠 Análise tática (formação)          ║
║  6. ⚔️  Comparar jogadores                ║
║  7. 🎮 Fantasy/Cartola                    ║
║  8. 💬 Pergunta livre                     ║
║  0. ❌ Sair                               ║
╚═══════════════════════════════════════════╝
        """)

    def run(self):
        print("🤖 Iniciando Futebol AI...")

        while True:
            self.show_menu()
            choice = input("Escolha uma opção: ").strip()

            if choice == "0":
                print("👋 Até logo, torcedor!")
                break

            elif choice == "1":
                self._analyze_live()

            elif choice == "2":
                self._match_stats()

            elif choice == "3":
                self._predict_match()

            elif choice == "4":
                self._scout_player()

            elif choice == "5":
                self._tactical_analysis()

            elif choice == "6":
                self._compare_players()

            elif choice == "7":
                self._fantasy_team()

            elif choice == "8":
                self._free_question()

            else:
                print("❌ Opção inválida!")

            input("
Pressione ENTER para continuar...")

    def _analyze_live(self):
        if not self.api:
            print("❌ API não configurada")
            return

        print("
🔴 Jogos ao vivo:")
        live = self.api.get_live_matches()

        if not live:
            print("Nenhum jogo ao vivo no momento.")
            return

        for i, match in enumerate(live[:10], 1):
            home = match['teams']['home']['name']
            away = match['teams']['away']['name']
            score = f"{match['goals']['home']} - {match['goals']['away']}"
            time = match['fixture']['status']['elapsed']
            print(f"  {i}. {home} {score} {away} ({time}')")

        choice = input("
Escolha o número do jogo (ou 0 para voltar): ").strip()
        if choice == "0":
            return

        try:
            idx = int(choice) - 1
            fixture_id = live[idx]['fixture']['id']
            print(f"
🧠 Analisando jogo {fixture_id}...")

            analysis = self.analyzer.analyze_match(fixture_id)
            response = self.ai.analyze_live_match(fixture_id, analysis)
            print(f"
{response}")
        except (ValueError, IndexError):
            print("❌ Escolha inválida")

    def _match_stats(self):
        fixture_id = input("ID da partida: ").strip()
        if not fixture_id.isdigit():
            print("❌ ID inválido")
            return

        print("
📊 Buscando estatísticas...")
        analysis = self.analyzer.analyze_match(int(fixture_id))
        print(json.dumps(analysis, ensure_ascii=False, indent=2))

    def _predict_match(self):
        team1 = input("Time mandante: ").strip()
        team2 = input("Time visitante: ").strip()

        print(f"
🔮 Analisando {team1} vs {team2}...")
        response = self.ai.predict_match(team1, team2)
        print(f"
{response}")

    def _scout_player(self):
        player = input("Nome do jogador: ").strip()
        print(f"
👤 Gerando relatório de {player}...")
        response = self.ai.scout_player(player)
        print(f"
{response}")

    def _tactical_analysis(self):
        formation = input("Formação (ex: 4-3-3): ").strip()
        philosophy = input("Filosofia (opcional): ").strip()

        print(f"
🧠 Analisando {formation}...")
        response = self.ai.tactical_breakdown(formation, philosophy)
        print(f"
{response}")

    def _compare_players(self):
        p1 = input("Jogador 1: ").strip()
        p2 = input("Jogador 2: ").strip()
        era = input("Era de comparação (opcional): ").strip()

        print(f"
⚔️ Comparando {p1} vs {p2}...")
        response = self.ai.historical_comparison(p1, p2, era)
        print(f"
{response}")

    def _fantasy_team(self):
        budget = input("Orçamento (créditos): ").strip()
        league = input("Liga (ex: Brasileirão, Premier League): ").strip()

        print(f"
🎮 Montando time com {budget} créditos...")
        response = self.ai.fantasy_team_builder(int(budget), league)
        print(f"
{response}")

    def _free_question(self):
        print("
💬 Faça sua pergunta (sobre futebol ou qualquer coisa):")
        question = input("> ").strip()

        print("
🤖 Pensando...")
        response = self.ai.ask(question)
        print(f"
{response}")


def main():
    bot = FutebolBot()
    bot.run()


if __name__ == "__main__":
    main()
