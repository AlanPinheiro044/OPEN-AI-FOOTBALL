# Futebol AI - Análise Exploratória
# Execute no Jupyter: jupyter notebook notebooks/exploratory.ipynb

import json
import pandas as pd
import matplotlib.pyplot as plt

# Carregar dados de partidas
with open('../data/matches/live_matches.json', 'r') as f:
    matches = json.load(f)

print(f"Total de jogos: {len(matches)}")

# Análise de ligas
leagues = {}
for match in matches:
    league = match['league']['name']
    leagues[league] = leagues.get(league, 0) + 1

print("Jogos por liga:")
for league, count in sorted(leagues.items(), key=lambda x: -x[1]):
    print(f"  {league}: {count}")

# Estatísticas de gols
goals_home = [m['goals']['home'] or 0 for m in matches]
goals_away = [m['goals']['away'] or 0 for m in matches]

print(f"Média de gols mandante: {sum(goals_home)/len(goals_home):.2f}")
print(f"Média de gols visitante: {sum(goals_away)/len(goals_away):.2f}")

# Visualização
plt.figure(figsize=(10, 6))
plt.hist([g for g in goals_home if g is not None], bins=range(8), alpha=0.7, label='Mandante')
plt.hist([g for g in goals_away if g is not None], bins=range(8), alpha=0.7, label='Visitante')
plt.xlabel('Gols')
plt.ylabel('Frequência')
plt.title('Distribuição de Gols')
plt.legend()
plt.show()
