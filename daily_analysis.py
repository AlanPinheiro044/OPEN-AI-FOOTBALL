"""
Gera análise diária automática dos jogos
Executado todo dia às 6h UTC
"""
import json
import os
from datetime import datetime
from llm_engine import FootballAI
from api_football import FootballAPI


def main():
    print(f"🧠 Gerando análise diária - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # Carregar dados do dia
    today_file = os.path.join("data", "matches", "today_matches.json")
    if not os.path.exists(today_file):
        print("⚠️ Dados do dia não encontrados")
        return

    with open(today_file, "r", encoding="utf-8") as f:
        matches = json.load(f)

    print(f"📊 {len(matches)} jogos hoje")

    # Gerar resumo com IA
    ai = FootballAI()

    # Preparar dados resumidos
    matches_summary = []
    for m in matches[:15]:  # Top 15 jogos
        matches_summary.append({
            "home": m['teams']['home']['name'],
            "away": m['teams']['away']['name'],
            "league": m['league']['name'],
            "time": m['fixture']['date'],
            "round": m['league'].get('round', ''),
        })

    analysis = ai.generate_daily_summary(matches_summary)

    # Salvar
    os.makedirs(os.path.join("data", "analysis"), exist_ok=True)
    filepath = os.path.join("data", "analysis", f"{datetime.now().strftime('%Y-%m-%d')}.md")

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(f"# 📅 Análise do Dia - {datetime.now().strftime('%d/%m/%Y')}

")
        f.write(analysis)
        f.write(f"

---
*Gerado automaticamente em {datetime.now().strftime('%H:%M')}*")

    print(f"💾 Análise salva: {filepath}")


if __name__ == "__main__":
    main()
