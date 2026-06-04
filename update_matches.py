"""
Atualiza dados de jogos ao vivo e do dia
Executado pelo GitHub Actions a cada 15 minutos
"""
import json
import os
from datetime import datetime
from api_football import FootballAPI


def save_json(data, filename):
    """Salva dados em JSON no diretório data/"""
    filepath = os.path.join("data", filename)
    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"💾 Salvo: {filepath} ({len(data)} registros)")


def main():
    print("=" * 60)
    print(f"⚽ Atualizando dados - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    try:
        api = FootballAPI()
    except ValueError as e:
        print(f"⚠️ {e}")
        print("Criando dados de exemplo...")
        save_json([], "matches/live_matches.json")
        save_json([], "matches/today_matches.json")
        return

    # 1. Jogos ao vivo
    print("
🔴 Buscando jogos ao vivo...")
    live = api.get_live_matches()
    save_json(live, "matches/live_matches.json")

    # 2. Jogos do dia
    print("
📅 Buscando jogos de hoje...")
    today = api.get_fixtures_by_date()
    save_json(today, "matches/today_matches.json")

    # 3. Jogos de amanhã
    print("
📅 Buscando jogos de amanhã...")
    tomorrow = (datetime.now() + __import__('datetime').timedelta(days=1)).strftime("%Y-%m-%d")
    tomorrow_matches = api.get_fixtures_by_date(tomorrow)
    save_json(tomorrow_matches, "matches/tomorrow_matches.json")

    # 4. Classificações das principais ligas
    print("
🏆 Buscando classificações...")
    current_year = datetime.now().year
    season = current_year if datetime.now().month >= 7 else current_year - 1

    standings = {}
    for league_name, league_id in api.LEAGUES.items():
        try:
            league_standings = api.get_standings(league_id, season)
            standings[league_name] = {
                "id": league_id,
                "season": season,
                "standings": league_standings
            }
            print(f"  ✅ {league_name}: {len(league_standings)} times")
        except Exception as e:
            print(f"  ⚠️ {league_name}: {e}")

    save_json(standings, "standings.json")

    # 5. Artilheiros
    print("
⚽ Buscando artilheiros...")
    top_scorers = {}
    for league_name, league_id in list(api.LEAGUES.items())[:6]:  # Top 6 ligas
        try:
            scorers = api.get_top_scorers(league_id, season)
            top_scorers[league_name] = scorers[:10]  # Top 10
            print(f"  ✅ {league_name}: {len(scorers)} artilheiros")
        except Exception as e:
            print(f"  ⚠️ {league_name}: {e}")

    save_json(top_scorers, "players/top_scorers.json")

    # 6. Resumo
    print("
" + "=" * 60)
    print("✅ Atualização completa!")
    print(f"   • Jogos ao vivo: {len(live)}")
    print(f"   • Jogos hoje: {len(today)}")
    print(f"   • Ligas atualizadas: {len(standings)}")
    print("=" * 60)


if __name__ == "__main__":
    main()
