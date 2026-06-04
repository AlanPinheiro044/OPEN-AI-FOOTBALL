"""
Atualiza classificações dos campeonatos
"""
import json
import os
from datetime import datetime
from api_football import FootballAPI


def main():
    print(f"🏆 Atualizando classificações - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    try:
        api = FootballAPI()
    except ValueError:
        print("API não configurada, pulando...")
        return

    current_year = datetime.now().year
    season = current_year if datetime.now().month >= 7 else current_year - 1

    standings = {}
    for league_name, league_id in api.LEAGUES.items():
        try:
            data = api.get_standings(league_id, season)
            standings[league_name] = {
                "updated_at": datetime.now().isoformat(),
                "season": season,
                "data": data
            }
            print(f"  ✅ {league_name}")
        except Exception as e:
            print(f"  ⚠️ {league_name}: {e}")

    filepath = os.path.join("data", "standings.json")
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(standings, f, ensure_ascii=False, indent=2)

    print(f"💾 Salvo: {filepath}")


if __name__ == "__main__":
    main()
