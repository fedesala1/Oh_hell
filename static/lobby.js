const socket = io();
let myPlayerIdx = null;
 
const urlParams = new URLSearchParams(window.location.search);
const gameId    = urlParams.get('game_id');
 
const playerName = LOGGED_USERNAME;

const savedIdx   = sessionStorage.getItem(SESSION_KEYS.playerIdx);
 
document.getElementById('gameIdCode').textContent = gameId;
 
socket.on('connect', () => {
    sessionStorage.setItem(SESSION_KEYS.playerName, LOGGED_USERNAME);
    if (savedIdx !== null) {
        myPlayerIdx = parseInt(savedIdx);
        socket.emit('rejoin_lobby', { game_id: gameId, player_idx: myPlayerIdx });
    } else {
        socket.emit('join_game', { game_id: gameId, player_name: LOGGED_USERNAME });
    }
});
 
socket.on('disconnect', () => showMessage('Connessione persa.', 'error'));
socket.on('error',      (data) => showMessage(data.message, 'error'));
 
socket.on('game_joined', (data) => {
    myPlayerIdx = data.player_idx;
    saveSession(data.game_id, data.player_idx);
    showMessage('In attesa degli altri giocatori...', 'success');
});
 
socket.on('game_update', (state) => {
    myPlayerIdx = state.your_index;

    if (state.your_index !== undefined) {
        sessionStorage.setItem('ohHellPlayerIdx', state.your_index);
    }

    const area = document.getElementById('playersArea');
    area.innerHTML = '';
    state.players.forEach((player, idx) => {
        area.appendChild(buildPlayerCard(player, idx, myPlayerIdx));
    });

    equalizePlayerCards();
 
    if (state.fase !== 'waiting') {
        const tournamentId = new URLSearchParams(window.location.search).get('tournament_id');
        const dest = tournamentId
            ? `/game?game_id=${gameId}&tournament_id=${tournamentId}`
            : `/game?game_id=${gameId}`;
        window.location.href = dest;
    }
});

function buildPlayerCard(player, idx, myIdx) {
    const isYou = idx === myIdx;
    const div   = document.createElement('div');
    div.className = `player-card ${isYou ? 'you' : ''}`;
    div.innerHTML = `
        <h3>${escapeHtml(player.name)}${isYou ? ' <span class="you-badge">(Tu)</span>' : ''}</h3>
        <div class="player-stats">
            <div class="stat">In attesa...</div>
        </div>
    `;
    return div;
}

function equalizePlayerCards() {
    const cards = document.querySelectorAll('.player-card');
    cards.forEach(c => c.style.width = '');
    let maxW = 0;
    cards.forEach(c => { maxW = Math.max(maxW, c.offsetWidth); });
    cards.forEach(c => { c.style.width = maxW + 'px'; });
}