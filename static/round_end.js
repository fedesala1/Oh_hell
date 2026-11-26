const socket      = io();
const gameId      = loadGameId();
let   myPlayerIdx = loadPlayerIdx();
let   redirecting = false;

if (gameId) sessionStorage.setItem(SESSION_KEYS.gameId, gameId);

socket.on('connect',    () => doRejoin());
socket.on('disconnect', () => showMessage('Connessione persa.', 'error'));
socket.on('error',      (data) => showMessage(data.message, 'error'));

if (socket.connected) setTimeout(doRejoin, 50);

socket.on('game_update', (state) => {
    if (redirecting) return;
    updatePlayerIdx(state);

    if (state.fase !== 'round_end') {
        redirecting = true;
        redirectToPhase(state.fase, gameId);
        return;
    }

    updateRoundTitle(state.current_round);
    renderScoreTable(state.players);
});

function doRejoin() {
    if (!gameId || myPlayerIdx < 0) return;
    socket.emit('rejoin_lobby', { game_id: gameId, player_idx: myPlayerIdx });
}

function updatePlayerIdx(state) {
    if (state.your_index === undefined || state.your_index === null) return;
    myPlayerIdx = state.your_index;
    saveSession(gameId, state.your_index);
}

function updateRoundTitle(currentRound) {
    const h2 = document.querySelector('.round-end h2');
    if (h2) h2.textContent = `Fine Round ${currentRound}`;
}

function renderScoreTable(players) {
    const tbody = document.querySelector('.scores-table tbody');
    if (!tbody) return;
    const sorted = sortByScore(players);
    tbody.innerHTML = '';
    sorted.forEach(player => tbody.appendChild(createScoreRow(player)));
}

function sortByScore(players) {
    return [...players]
        .map((player, idx) => ({ ...player, originalIdx: idx }))
        .sort((a, b) => b.punti - a.punti);
}

function createScoreRow(player) {
    const isYou = player.originalIdx === myPlayerIdx;
    const delta = computeScoreDelta(player);
    const tr    = document.createElement('tr');
    if (isYou) tr.className = 'score-row--you';
    tr.appendChild(createNameCell(player.name, isYou));
    tr.appendChild(createCenteredCell(player.numero_detto ?? '?'));
    tr.appendChild(createCenteredCell(player.mani_vinte));
    tr.appendChild(createDeltaCell(delta));
    tr.appendChild(createCenteredCell(player.punti, true));
    return tr;
}

function computeScoreDelta(player) {
    if (player.numero_detto === null) return 0;
    const success = player.mani_vinte === player.numero_detto;
    return success
        ? (player.numero_detto + 1) * 10
        : -Math.abs(player.numero_detto - player.mani_vinte) * 10;
}

function createNameCell(name, isYou) {
    const td = document.createElement('td');
    td.innerHTML = escapeHtml(name) + (isYou ? ' <em>(Tu)</em>' : '');
    return td;
}

function createCenteredCell(value, bold = false) {
    const td = document.createElement('td');
    td.style.textAlign = 'center';
    td.innerHTML = bold ? `<strong>${value}</strong>` : value;
    return td;
}

function createDeltaCell(delta) {
    const td   = document.createElement('td');
    td.className  = delta >= 0 ? 'score-cell--positive' : 'score-cell--negative';
    td.textContent = delta >= 0 ? `+${delta}` : `${delta}`;
    return td;
}

function requestNextRound() {
    disableNextRoundButton();
    socket.emit('next_round');
}

function disableNextRoundButton() {
    const btn = document.querySelector('.round-end button');
    if (btn) btn.disabled = true;
}