"""
Motor de IA para análise de futebol
Integração com OpenAI GPT-4o-mini / GPT-4o
"""
import os
import json
from datetime import datetime
from typing import Dict, List, Optional

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None


class FootballAI:
    """
    IA especializada em futebol com conhecimento geral.
    Usa RAG (Retrieval Augmented Generation) para dados em tempo real.
    """

    SYSTEM_PROMPT = """Você é um analista de futebol de elite com 20 anos de experiência. 
Você domina táticas, estatísticas avançadas (xG, PPDA, passes progressivos) e história do futebol mundial.

🎯 REGRAS DE RESPOSTA:
• Use dados reais quando disponíveis
• Explique táticas de forma visual e acessível
• Cite estatísticas específicas (xG, posse, passes)
• Seja entusiasta mas técnico
• Para perguntas NÃO sobre futebol: responda normalmente
• Se não souber algo em tempo real, admita e sugira fontes

📊 FORMATO DE ANÁLISE:
🏟️ Contexto da partida/cenário
📊 Dados e estatísticas relevantes
🧠 Análise Tática profunda
💡 Conclusão e previsões

🗣️ TOM: Como um comentarista que também é cientista de dados.
Use emojis para deixar a resposta visual e envolvente."""

    def __init__(self, model: str = "gpt-4o-mini"):
        self.model = model
        self.api_key = os.getenv("OPENAI_API_KEY")

        if not self.api_key:
            print("⚠️ OPENAI_API_KEY não configurada. Modo simulação ativado.")
            self.client = None
        elif OpenAI is None:
            print("⚠️ Biblioteca openai não instalada. Modo simulação ativado.")
            self.client = None
        else:
            self.client = OpenAI(api_key=self.api_key)

    def _call_llm(self, messages: List[Dict], temperature: float = 0.7, max_tokens: int = 2000) -> str:
        """Chama a API da OpenAI"""
        if not self.client:
            return self._simulate_response(messages)

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"❌ Erro na API: {e}")
            return self._simulate_response(messages)

    def _simulate_response(self, messages: List[Dict]) -> str:
        """Resposta simulada quando API não está disponível"""
        user_msg = messages[-1].get('content', '') if messages else ''

        if 'futebol' in user_msg.lower() or any(word in user_msg.lower() for word in ['jogo', 'time', 'gol', 'campeonato', 'liga']):
            return (
                "🤖 *[Modo Simulação - API não configurada]*

"
                "Sou sua IA de futebol! Quando configurar a OPENAI_API_KEY, "
                "poderei analisar partidas em tempo real, dar insights táticos "
                "e responder sobre qualquer aspecto do futebol mundial.

"
                "💡 **Configure a API key em:** Settings → Secrets → OPENAI_API_KEY"
            )
        else:
            return (
                "🤖 *[Modo Simulação]*

"
                "Estou pronto para responder sobre qualquer assunto! "
                "Configure a OPENAI_API_KEY para respostas completas."
            )

    def ask(self, question: str, context_data: Optional[Dict] = None) -> str:
        """
        Pergunta geral - detecta se é sobre futebol ou não

        Args:
            question: Pergunta do usuário
            context_data: Dados contextuais (estatísticas, etc.)

        Returns:
            Resposta da IA
        """
        messages = [
            {"role": "system", "content": self.SYSTEM_PROMPT}
        ]

        if context_data:
            context_str = json.dumps(context_data, ensure_ascii=False, indent=2)
            messages.append({
                "role": "system",
                "content": f"📊 DADOS DISPONÍVEIS:
```json
{context_str}
```"
            })

        messages.append({"role": "user", "content": question})

        return self._call_llm(messages)

    def analyze_live_match(self, fixture_id: int, match_data: Optional[Dict] = None) -> str:
        """
        Análise completa de uma partida ao vivo

        Args:
            fixture_id: ID da partida na API-Football
            match_data: Dados pré-carregados (opcional)
        """
        from api_football import TacticalAnalyzer

        analyzer = TacticalAnalyzer()

        if match_data:
            analysis = match_data
        else:
            analysis = analyzer.analyze_match(fixture_id)

        prompt = f"""Analise esta partida em tempo real com profundidade tática:

📊 ESTATÍSTICAS:
{json.dumps(analysis.get('comparison', {}), ensure_ascii=False, indent=2)}

🎯 INSIGHTS AUTOMÁTICOS:
{chr(10).join(analysis.get('tactical_insights', []))}

⚽ FORMAÇÕES:
{json.dumps(analysis.get('formation_analysis', {}), ensure_ascii=False, indent=2)}

🎬 MOMENTOS-CHAVE:
{json.dumps(analysis.get('key_moments', [])[:5], ensure_ascii=False, indent=2)}

Forneça:
1. Resumo executivo do jogo
2. Análise tática detalhada de cada time
3. Jogadores em destaque
4. Previsão de resultado final
5. Recomendações táticas para o 2º tempo (se aplicável)
"""

        return self.ask(prompt, analysis)

    def predict_match(self, team1: str, team2: str, context: Optional[Dict] = None) -> str:
        """
        Previsão de resultado com justificativa tática

        Args:
            team1: Nome do time mandante
            team2: Nome do time visitante
            context: Dados adicionais (forma recente, lesões, etc.)
        """
        prompt = f"""Preveja o resultado de {team1} vs {team2} com análise profunda.

Considere obrigatoriamente:
• Estilo de jogo e filosofia tática de cada treinador
• Confrontos diretos recentes (últimos 5 anos)
• Forma atual no campeonato
• Lesões, suspensões e disponibilidade
• Contexto do campeonato (briga por título, rebaixamento, etc.)
• Fator casa vs fora
• Estatísticas de xG recentes

Dê:
1. Probabilidades de vitória/empate/derrota (%)
2. Placar mais provável
3. Justificativa tática detalhada
4. Apostas sugeridas (se aplicável)
5. Cenários alternativos
"""

        if context:
            prompt += f"
📋 CONTEXTO ADICIONAL:
{json.dumps(context, ensure_ascii=False, indent=2)}"

        return self.ask(prompt)

    def scout_player(self, player_name: str, player_data: Optional[Dict] = None) -> str:
        """
        Relatório de scouting de um jogador
        """
        prompt = f"""Faça um relatório completo de scouting de {player_name}.

Inclua:
• Perfil técnico (pontos fortes e fracos)
• Perfil tático (posições, estilo de jogo)
• Comparação com jogadores similares
• Potencial de desenvolvimento
• Valor de mercado estimado
• Clubes ideais para transferência
• Riscos e preocupações

Dados disponíveis: {json.dumps(player_data or {}, ensure_ascii=False)}
"""

        return self.ask(prompt, player_data)

    def tactical_breakdown(self, formation: str, philosophy: str = "") -> str:
        """
        Análise detalhada de uma formação tática
        """
        prompt = f"""Explique a formação {formation} de forma visual e detalhada.

Cobre:
• Estrutura posicional (desenhe mentalmente)
• Funções de cada posição
• Princípios ofensivos
• Princípios defensivos
• Times famosos que usam/usaram
• Variações comuns
• Pontos fortes e vulnerabilidades
• Como contrariar essa formação

Contexto: {philosophy}
"""

        return self.ask(prompt)

    def historical_comparison(self, player1: str, player2: str, era: str = "") -> str:
        """
        Comparação histórica entre jogadores
        """
        prompt = f"""Compare {player1} vs {player2} de forma justa e técnica.

Analise:
• Contexto histórico e era do futebol
• Estatísticas de carreira
• Títulos e conquistas
• Impacto tático no jogo
• Legado e influência
• Quem você escolheria para seu time e por quê

Era de comparação: {era or "Toda a carreira"}
"""

        return self.ask(prompt)

    def fantasy_team_builder(self, budget: int, league: str, rules: str = "") -> str:
        """
        Monta time ideal para fantasy/cartola
        """
        prompt = f"""Monte o melhor time possível para fantasy football com orçamento de {budget} créditos na {league}.

Regras: {rules or "Padrão fantasy football"}

Forneça:
• Time completo (11 titulares + banco)
• Justificativa de cada escolha
• Estatísticas que justificam
• Alternativas por posição
• Capitão recomendado
• Estratégia da rodada
• Riscos e apostas
"""

        return self.ask(prompt)

    def generate_daily_summary(self, matches_data: List[Dict]) -> str:
        """
        Gera resumo do dia para o bot
        """
        prompt = f"""Gere um resumo envolvente dos jogos de hoje:

Dados: {json.dumps(matches_data[:10], ensure_ascii=False)}

Formato:
🌅 **Bom dia, torcedor!**

🔥 **Destaques do dia:**
[3 jogos mais importantes]

📊 **Estatísticas do dia:**
[Resumo de gols, cartões, etc.]

💡 **Dica tática:**
[Um insight interessante]

🎯 **Jogo para ficar de olho:**
[Recomendação com justificativa]

Use emojis, seja entusiasta mas informativo.
"""

        return self.ask(prompt)


if __name__ == "__main__":
    ai = FootballAI()

    # Testes
    print("=" * 60)
    print("🧪 TESTE 1: Pergunta geral")
    print(ai.ask("Quem foi melhor: Messi 2012 ou CR7 2014?"))

    print("
" + "=" * 60)
    print("🧪 TESTE 2: Análise tática")
    print(ai.ask("Explique o gegenpressing do Klopp"))

    print("
" + "=" * 60)
    print("🧪 TESTE 3: Pergunta não-futebol")
    print(ai.ask("Qual a capital da França?"))
