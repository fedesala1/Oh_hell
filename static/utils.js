const DEFAULT_PLAYER_NAME  = 'Giocatore';
const MESSAGE_TIMEOUT_MS   = 3000;
const TRICK_MESSAGE_TIMEOUT_MS = 2000;

const SESSION_KEYS = {
    playerName : 'ohHellPlayerName',
    playerIdx  : 'ohHellPlayerIdx',
    gameId     : 'ohHellGameId',
};

const PHASE_ROUTES = {
    bidding   : '/game',
    playing   : '/game_playing',
    round_end : '/round_end',
    game_end  : '/game_end',
};

function loadPlayerIdx() {
    const saved = sessionStorage.getItem(SESSION_KEYS.playerIdx);
    if (saved === null || saved === '') return -1;
    const parsed = parseInt(saved);
    return isNaN(parsed) ? -1 : parsed;
}

function saveSession(gameId, playerIdx) {
    sessionStorage.setItem(SESSION_KEYS.gameId,    gameId);
    sessionStorage.setItem(SESSION_KEYS.playerIdx, playerIdx);
}

function loadGameId() {
    const fromUrl = new URLSearchParams(window.location.search).get('game_id');
    return fromUrl || sessionStorage.getItem(SESSION_KEYS.gameId);
}

function escapeHtml(str) {
    return String(str)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;');
}

function showMessage(text, type = '') {
    const area = document.getElementById('messageArea');
    if (!area) return;
    area.innerHTML = `<div class="message ${type}">${text}</div>`;
    setTimeout(() => { area.innerHTML = ''; }, MESSAGE_TIMEOUT_MS);
}

function redirectToPhase(phase, gameId) {
    const target = PHASE_ROUTES[phase];
    if (!target) return;
    const tournamentId = typeof TOURNAMENT_ID !== 'undefined' ? TOURNAMENT_ID : '';
    const suffix = tournamentId ? `&tournament_id=${tournamentId}` : '';
    window.location.href = `${target}?game_id=${gameId}${suffix}`;
}