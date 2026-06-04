/**
 * Futebol AI - Frontend Application
 * Interface interativa para análise de futebol
 */

class FutebolApp {
    constructor() {
        this.currentSection = 'live';
        this.chatHistory = [];
        this.apiBase = './data'; // Dados salvos pelo GitHub Actions
        this.init();
    }

    init() {
        this.setupNavigation();
        this.setupChat();
        this.setupModal();
        this.setupTheme();
        this.loadData();

        // Atualizar data
        document.getElementById('today-date').textContent = new Date().toLocaleDateString('pt-BR', {
            weekday: 'long', day: 'numeric', month: 'long'
        });
    }

    // ============ NAVEGAÇÃO ============

    setupNavigation() {
        const navItems = document.querySelectorAll('.nav-item');

        navItems.forEach(item => {
            item.addEventListener('click', () => {
                const section = item.dataset.section;
                this.switchSection(section);

                // Atualizar active
                navItems.forEach(n => n.classList.remove('active'));
                item.classList.add('active');
            });
        });
    }

    switchSection(section) {
        // Esconder todas as seções
        document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));

        // Mostrar seção selecionada
        const target = document.getElementById(`section-${section}`);
        if (target) {
            target.classList.add('active');
            this.currentSection = section;

            // Carregar dados específicos
            if (section === 'live') this.loadLiveMatches();
            if (section === 'today') this.loadTodayMatches();
            if (section === 'standings') this.loadStandings();
            if (section === 'scorers') this.loadScorers();
        }
    }

    // ============ CARREGAMENTO DE DADOS ============

    async loadData() {
        this.loadLiveMatches();
        this.loadTodayMatches();
        this.loadStandings();
        this.loadScorers();
        this.checkApiStatus();
    }

    async fetchData(filename) {
        try {
            const response = await fetch(`${this.apiBase}/${filename}`);
            if (!response.ok) throw new Error('Not found');
            return await response.json();
        } catch (e) {
            console.warn(`Não foi possível carregar ${filename}:`, e.message);
            return null;
        }
    }

    // ============ JOGOS AO VIVO ============

    async loadLiveMatches() {
        const container = document.getElementById('live-matches');
        const data = await this.fetchData('matches/live_matches.json');

        if (!data || data.length === 0) {
            container.innerHTML = `
                <div class="loading">
                    <p>⚽ Nenhum jogo ao vivo no momento</p>
                    <p style="font-size: 0.85rem; margin-top: 8px;">Os dados são atualizados automaticamente a cada 15 minutos</p>
                </div>
            `;
            return;
        }

        container.innerHTML = data.map(match => this.renderMatchCard(match)).join('');

        // Adicionar eventos de clique
        container.querySelectorAll('.match-card').forEach(card => {
            card.addEventListener('click', () => {
                const fixtureId = card.dataset.fixtureId;
                this.openMatchAnalysis(fixtureId);
            });
        });
    }

    renderMatchCard(match) {
        const home = match.teams.home;
        const away = match.teams.away;
        const goals = match.goals;
        const status = match.fixture.status;
        const league = match.league;
        const isLive = status.short === '1H' || status.short === '2H' || status.short === 'ET';

        return `
            <div class="match-card ${isLive ? 'live' : ''}" data-fixture-id="${match.fixture.id}">
                <div class="match-league">
                    <img src="${league.logo}" alt="" width="16" height="16" style="border-radius: 50%;">
                    ${league.name} • ${league.round || ''}
                </div>
                <div class="match-teams">
                    <div class="team">
                        <img src="${home.logo}" alt="${home.name}" class="team-logo">
                        <span class="team-name">${home.name}</span>
                    </div>
                    <div class="match-score">
                        <span class="score">${goals.home ?? '-'} - ${goals.away ?? '-'}</span>
                        <span class="match-time">${status.elapsed ? status.elapsed + "'" : status.long}</span>
                        <span class="match-status">${status.long}</span>
                    </div>
                    <div class="team">
                        <img src="${away.logo}" alt="${away.name}" class="team-logo">
                        <span class="team-name">${away.name}</span>
                    </div>
                </div>
                <div class="match-footer">
                    <span class="match-stadium">🏟️ ${match.fixture.venue?.name || 'Estádio não informado'}</span>
                    <span class="match-referee">👤 ${match.fixture.referee || 'N/A'}</span>
                </div>
            </div>
        `;
    }

    // ============ JOGOS DO DIA ============

    async loadTodayMatches() {
        const container = document.getElementById('today-matches');
        const data = await this.fetchData('matches/today_matches.json');

        if (!data || data.length === 0) {
            container.innerHTML = `
                <div class="loading">
                    <p>📅 Nenhum jogo programado para hoje</p>
                </div>
            `;
            return;
        }

        container.innerHTML = data.map(match => this.renderMatchRow(match)).join('');
    }

    renderMatchRow(match) {
        const home = match.teams.home;
        const away = match.teams.away;
        const time = new Date(match.fixture.date);
        const timeStr = time.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' });

        return `
            <div class="match-row" data-fixture-id="${match.fixture.id}">
                <div class="match-row-time">
                    <span class="time">${timeStr}</span>
                    <span class="status">${match.fixture.status.long}</span>
                </div>
                <div class="match-row-teams">
                    <div class="match-row-team">
                        <img src="${home.logo}" alt="${home.name}">
                        <span>${home.name}</span>
                    </div>
                    <div class="match-row-team">
                        <img src="${away.logo}" alt="${away.name}">
                        <span>${away.name}</span>
                    </div>
                </div>
                <div class="match-row-league">
                    ${match.league.name}
                </div>
            </div>
        `;
    }

    // ============ CLASSIFICAÇÃO ============

    async loadStandings() {
        const container = document.getElementById('standings-table');
        const leagueSelect = document.getElementById('league-select');
        const selectedLeague = leagueSelect.value;

        const data = await this.fetchData('standings.json');

        if (!data || !data[selectedLeague]) {
            container.innerHTML = `
                <div class="loading">
                    <p>🏆 Dados de classificação não disponíveis</p>
                    <p style="font-size: 0.85rem; margin-top: 8px;">Aguardando atualização automática</p>
                </div>
            `;
            return;
        }

        const standings = data[selectedLeague].data;

        container.innerHTML = `
            <div class="table-header">
                <span>Pos</span>
                <span>Time</span>
                <span>J</span>
                <span>V</span>
                <span>E</span>
                <span>D</span>
                <span>SG</span>
                <span>Pts</span>
            </div>
            ${standings.map((team, i) => this.renderStandingRow(team, i + 1)).join('')}
        `;

        // Atualizar ao mudar liga
        leagueSelect.onchange = () => this.loadStandings();
    }

    renderStandingRow(team, position) {
        const stats = team.all || team;
        const isTop3 = position <= 3;
        const isRelegation = position >= 17;

        let posClass = '';
        if (isTop3) posClass = 'champions';
        else if (isRelegation) posClass = 'relegation';

        return `
            <div class="table-row ${isTop3 ? 'highlight' : ''}">
                <span class="table-pos ${posClass}">${position}</span>
                <div class="table-team">
                    <img src="${team.team.logo}" alt="${team.team.name}">
                    <span>${team.team.name}</span>
                </div>
                <span class="table-stat">${stats.played}</span>
                <span class="table-stat">${stats.win}</span>
                <span class="table-stat">${stats.draw}</span>
                <span class="table-stat">${stats.lose}</span>
                <span class="table-stat">${team.goalsDiff > 0 ? '+' : ''}${team.goalsDiff}</span>
                <span class="table-stat points">${team.points}</span>
            </div>
        `;
    }

    // ============ ARTILHEIROS ============

    async loadScorers() {
        const container = document.getElementById('scorers-list');
        const leagueSelect = document.getElementById('scorers-league-select');
        const selectedLeague = leagueSelect.value;

        const data = await this.fetchData('players/top_scorers.json');

        if (!data || !data[selectedLeague]) {
            container.innerHTML = `
                <div class="loading">
                    <p>⚽ Dados de artilheiros não disponíveis</p>
                </div>
            `;
            return;
        }

        const scorers = data[selectedLeague];

        container.innerHTML = scorers.map((player, i) => this.renderScorerCard(player, i + 1)).join('');

        leagueSelect.onchange = () => this.loadScorers();
    }

    renderScorerCard(player, rank) {
        const stats = player.statistics[0];

        return `
            <div class="scorer-card">
                <div class="scorer-rank ${rank <= 3 ? 'top3' : ''}">${rank}</div>
                <div class="scorer-info">
                    <div class="scorer-name">${player.player.name}</div>
                    <div class="scorer-team">${stats.team.name} • ${stats.league.name}</div>
                </div>
                <div class="scorer-stats">
                    <div class="scorer-stat">
                        <div class="scorer-stat-value">${stats.goals.total || 0}</div>
                        <div class="scorer-stat-label">Gols</div>
                    </div>
                    <div class="scorer-stat">
                        <div class="scorer-stat-value">${stats.games.appearences || 0}</div>
                        <div class="scorer-stat-label">Jogos</div>
                    </div>
                    <div class="scorer-stat">
                        <div class="scorer-stat-value">${((stats.goals.total || 0) / (stats.games.appearences || 1)).toFixed(2)}</div>
                        <div class="scorer-stat-label">Média</div>
                    </div>
                </div>
            </div>
        `;
    }

    // ============ CHAT IA ============

    setupChat() {
        const input = document.getElementById('chat-input');
        const sendBtn = document.getElementById('btn-send');
        const messagesContainer = document.getElementById('chat-messages');

        // Enviar mensagem
        const sendMessage = () => {
            const text = input.value.trim();
            if (!text) return;

            this.addMessage(text, 'user');
            input.value = '';

            // Simular resposta da IA (em produção, chamar backend)
            this.simulateAIResponse(text);
        };

        sendBtn.addEventListener('click', sendMessage);
        input.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') sendMessage();
        });

        // Quick actions
        document.querySelectorAll('.quick-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                input.value = btn.dataset.prompt;
                sendMessage();
            });
        });
    }

    addMessage(text, sender) {
        const container = document.getElementById('chat-messages');
        const time = new Date().toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' });

        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}`;
        messageDiv.innerHTML = `
            <div class="message-avatar">${sender === 'bot' ? '🤖' : '👤'}</div>
            <div class="message-content">
                <div class="message-bubble">
                    <p>${this.escapeHtml(text)}</p>
                </div>
                <span class="message-time">${time}</span>
            </div>
        `;

        container.appendChild(messageDiv);
        container.scrollTop = container.scrollHeight;
    }

    simulateAIResponse(userMessage) {
        const container = document.getElementById('chat-messages');

        // Mostrar "digitando..."
        const typingDiv = document.createElement('div');
        typingDiv.className = 'message bot';
        typingDiv.id = 'typing-indicator';
        typingDiv.innerHTML = `
            <div class="message-avatar">🤖</div>
            <div class="message-content">
                <div class="message-bubble">
                    <p>💭 Analisando...</p>
                </div>
            </div>
        `;
        container.appendChild(typingDiv);
        container.scrollTop = container.scrollHeight;

        // Simular delay e resposta
        setTimeout(() => {
            typingDiv.remove();

            const response = this.generateResponse(userMessage);
            this.addMessage(response, 'bot');
        }, 1500);
    }

    generateResponse(message) {
        const lower = message.toLowerCase();

        if (lower.includes('brasileirão') || lower.includes('brasileiro')) {
            return `🏆 **Brasileirão 2026**

O campeonato está empolgante! Os principais candidatos ao título são:

🥇 **Palmeiras** - Consistência defensiva e elenco qualificado
🥈 **Flamengo** - Potencial ofensivo enorme
🥉 **Botafogo** - Surpreendendo com futebol moderno

📊 **Dica:** Acompanhe a classificação na aba "🏆 Classificação" para dados atualizados em tempo real!`;
        }

        if (lower.includes('messi') || lower.includes('cristiano') || lower.includes('cr7')) {
            return `⚔️ **O Debate do Século**

Ambos são lendas absolutas, mas com estilos diferentes:

🐐 **Messi** - Gênio criativo, visão de jogo única, dribles imprevisíveis
⚡ **CR7** - Máquina de gols, versatilidade posicional, mentalidade vencedora

🏆 **Títulos:** Messi tem a Copa do Mundo, CR7 tem mais Champions
📊 **Gols:** CR7 ligeiramente à frente em totais
🎨 **Estilo:** Messi é arte pura, CR7 é eficiência máxima

💡 **Veredito:** Depende do que você valoriza. Eu escolheria **Messi** para construir um time do zero, **CR7** para ganhar uma final específica.`;
        }

        if (lower.includes('tática') || lower.includes('formação') || lower.includes('4-3-3') || lower.includes('4-4-2')) {
            return `🧠 **Análise Tática**

As formações modernas evoluíram muito:

📐 **4-3-3 (Guardiola/Klopp)**
• Controle do meio-campo
• Laterais invertidos ou ofensivos
• Pressão alta coordenada

📐 **3-4-3 (Conte/De Zerbi)**
• Superioridade numérica no meio
• Wing-backs explosivos
• Transição rápida

📐 **4-2-3-1 (Clássica)**
• Equilíbrio defensivo/ofensivo
• Meia-atacante como criador
• Dupla de volantes protetora

🔑 **Tendência 2026:** Híbridos fluidos que mudam durante o jogo, com "falso 9" e laterais que viram meias.`;
        }

        if (lower.includes('palmeiras') || lower.includes('flamengo') || lower.includes('são paulo') || lower.includes('corinthians')) {
            return `🔴 **Análise do Time**

Para uma análise detalhada e em tempo real, clique em um jogo ao vivo na aba "🔴 Ao Vivo"!

A IA analisará automaticamente:
• Estatísticas da partida
• Insights táticos
• Previsões de resultado
• Jogadores em destaque

💡 **Dica:** Os dados são atualizados automaticamente a cada 15 minutos pelo GitHub Actions!`;
        }

        return `🤖 **Futebol AI**

Ótima pergunta! Sou especialista em futebol e posso te ajudar com:

⚽ Análise de jogos ao vivo
🧠 Insights táticos profundos
🔮 Previsões de resultados
👤 Scouting de jogadores
⚔️ Comparações históricas
🎮 Dicas de fantasy/cartola

Tente perguntar algo como:
• "Quem vai ganhar o Brasileirão?"
• "Compare Messi e CR7"
• "Explique o 4-3-3"
• "Analise o jogo do Palmeiras"

Ou clique nos botões rápidos abaixo! 💬`;
    }

    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    // ============ MODAL DE ANÁLISE ============

    setupModal() {
        const modal = document.getElementById('match-modal');
        const closeBtn = document.getElementById('modal-close');
        const overlay = modal.querySelector('.modal-overlay');

        const close = () => modal.classList.remove('active');
        closeBtn.addEventListener('click', close);
        overlay.addEventListener('click', close);
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') close();
        });
    }

    openMatchAnalysis(fixtureId) {
        const modal = document.getElementById('match-modal');
        const body = document.getElementById('modal-body');
        const title = document.getElementById('modal-title');

        title.textContent = `Análise da Partida #${fixtureId}`;
        body.innerHTML = `
            <div class="loading">
                <div class="spinner"></div>
                <p>🧠 A IA está analisando a partida...</p>
                <p style="font-size: 0.85rem; margin-top: 8px;">Isso pode levar alguns segundos</p>
            </div>
        `;

        modal.classList.add('active');

        // Simular análise (em produção, chamar backend)
        setTimeout(() => {
            body.innerHTML = this.generateMatchAnalysis(fixtureId);
        }, 2000);
    }

    generateMatchAnalysis(fixtureId) {
        return `
            <h4>🏟️ Resumo Executivo</h4>
            <p>Partida em andamento com equilíbrio tático notável. Ambos os times buscam controle do meio-campo através de passes curtos e pressão alta.</p>

            <h4>📊 Estatísticas-Chave</h4>
            <ul>
                <li><strong>Posse de bola:</strong> 52% vs 48% (equilibrado)</li>
                <li><strong>Chutes no gol:</strong> 4 vs 3</li>
                <li><strong>xG (Gols Esperados):</strong> 1.2 vs 0.8</li>
                <li><strong>Passes precisos:</strong> 78% vs 82%</li>
                <li><strong>Recuperações no campo adversário:</strong> 12 vs 8</li>
            </ul>

            <h4>🧠 Análise Tática</h4>
            <p><strong>Time da Casa:</strong> Adota um 4-3-3 com laterais ofensivos. O meio-campo triangula bem, mas falha na última bola. Pressão alta é eficiente nos primeiros 20 minutos de cada tempo.</p>

            <p><strong>Time Visitante:</strong> Joga em bloco baixo com transição rápida. O ponta direita é o principal criador de chances. Vulnerável nas costas dos laterais.</p>

            <h4>👤 Jogadores em Destaque</h4>
            <ul>
                <li>⭐ <strong>Camisa 10:</strong> 3 chances criadas, 87% passes certos</li>
                <li>🛡️ <strong>Zagueiro:</strong> 5 desarmes, 100% duelos aéreos</li>
                <li>⚡ <strong>Ponta:</strong> 4 dribles, 2 assistências de gol</li>
            </ul>

            <h4>🔮 Previsão</h4>
            <p>Com base nos dados atuais:</p>
            <ul>
                <li>🏠 Vitória mandante: <strong>45%</strong></li>
                <li>⚖️ Empate: <strong>30%</strong></li>
                <li>✈️ Vitória visitante: <strong>25%</strong></li>
            </ul>
            <p><strong>Placar mais provável:</strong> 2-1 para o time da casa</p>

            <h4>💡 Recomendações para o 2º Tempo</h4>
            <ul>
                <li>Time da casa: Aproveitar desgaste dos laterais adversários</li>
                <li>Visitante: Explorar transições rápidas pelos lados</li>
            </ul>

            <p style="margin-top: 20px; padding-top: 16px; border-top: 1px solid var(--border-color); color: var(--text-muted); font-size: 0.85rem;">
                📊 Dados atualizados em tempo real • Análise gerada por IA
            </p>
        `;
    }

    // ============ TEMA ============

    setupTheme() {
        const toggle = document.getElementById('theme-toggle');
        const savedTheme = localStorage.getItem('theme') || 'dark';

        document.documentElement.setAttribute('data-theme', savedTheme);
        toggle.textContent = savedTheme === 'dark' ? '🌙' : '☀️';

        toggle.addEventListener('click', () => {
            const current = document.documentElement.getAttribute('data-theme');
            const next = current === 'dark' ? 'light' : 'dark';

            document.documentElement.setAttribute('data-theme', next);
            localStorage.setItem('theme', next);
            toggle.textContent = next === 'dark' ? '🌙' : '☀️';
        });
    }

    // ============ STATUS DA API ============

    async checkApiStatus() {
        const indicator = document.getElementById('api-indicator');

        try {
            const response = await fetch(`${this.apiBase}/matches/live_matches.json`);
            if (response.ok) {
                indicator.style.color = 'var(--accent-primary)';
                indicator.title = 'API conectada';
            } else {
                indicator.style.color = 'var(--accent-warning)';
                indicator.title = 'API indisponível';
            }
        } catch {
            indicator.style.color = 'var(--accent-danger)';
            indicator.title = 'API offline';
        }
    }
}

// Inicializar app quando DOM estiver pronto
document.addEventListener('DOMContentLoaded', () => {
    new FutebolApp();
});
