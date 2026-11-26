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

    if (state.fase !== 'bidding') {
        redirecting = true;
        redirectToPhase(state.fase, gameId);
        return;
    }

    renderPlayers(state);
    renderTrump(state);
    renderBidding(state);
    renderHand(state);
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

function equalizePlayerCards() {
    const cards = document.querySelectorAll('.player-card');
    cards.forEach(c => c.style.width = '');
    let maxW = 0;
    cards.forEach(c => { maxW = Math.max(maxW, c.offsetWidth); });
    cards.forEach(c => { c.style.width = maxW + 'px'; });
}

function renderPlayers(state) {
    const area = document.getElementById('playersArea');
    if (!area) return;
    area.innerHTML = '';
    state.players.forEach((player, idx) => {
        area.appendChild(createPlayerCard(player, idx, state.current_player_idx));
    });
    equalizePlayerCards();
}

function createPlayerCard(player, idx, currentPlayerIdx) {
    const isYou   = idx === myPlayerIdx;
    const isTurn  = idx === currentPlayerIdx;
    const classes = ['player-card', isYou ? 'you' : '', isTurn ? 'active' : '']
        .filter(Boolean).join(' ');
    const card = document.createElement('div');
    card.className = classes;
    card.innerHTML = `
        <h3>${escapeHtml(player.name)}${isYou ? ' <span class="you-badge">(Tu)</span>' : ''}</h3>
        <div class="stat">Dichiarato: <strong>${player.numero_detto ?? '?'}</strong></div>
        </div>
    `;
    return card;
}

function renderTrump(state) {
    const area = document.getElementById('trumpArea');
    if (!area || !state.briscola) return;
    area.innerHTML = buildTrumpHtml(state.briscola);
}

function buildTrumpHtml(briscola) {
    return `
        <div class="trump-display">
            <div class="trump-label">Briscola</div>
            <div class="trump-card">
                <img src="/static/cards/${briscola.valore}_di_${briscola.seme}.png"
                     alt="${briscola.valore} di ${briscola.seme}">
            </div>
        </div>
    `;
}

function renderBidding(state) {
    const area = document.getElementById('biddingArea');
    if (!area) return;
    area.classList.remove('hidden');

    const isMyTurn    = state.current_player_idx === myPlayerIdx;
    const forbiddenBid = computeForbiddenBid(state);

    area.innerHTML = isMyTurn
        ? buildBidInputHtml(state.n_cards_current, forbiddenBid)
        : buildWaitingHtml(state.players[state.current_player_idx]?.name ?? '?');
}

function computeForbiddenBid(state) {
    const declared    = state.players.filter(p => p.numero_detto !== null);
    const isLastBidder = declared.length === state.players.length - 1;
    if (!isLastBidder) return null;
    const totalSoFar = declared.reduce((sum, p) => sum + p.numero_detto, 0);
    return state.n_cards_current - totalSoFar;
}

function buildBidInputHtml(maxCards, forbiddenBid) {
    const warning = (forbiddenBid !== null && forbiddenBid >= 0)
        ? `<p class="bid-warning">Non puoi dichiarare ${forbiddenBid}</p>`
        : '';
    return `
        <div class="bid-row">
            <div class="bid-box">
                <label>Prese:</label>
                <input type="number" id="bidValue" min="0" max="${maxCards}" value="0"
                       oninput="validateBidInput(${maxCards}, ${JSON.stringify(forbiddenBid)})">
                ${warning}
            </div>
            <button id="confirmBidBtn" onclick="submitBid()" class="bid-btn">
                Conferma
            </button>
        </div>
    `;
}

function buildWaitingHtml(playerName) {
    return `
        <div class="bid-row">
            <p class="waiting-label">In attesa di <strong>${escapeHtml(playerName)}</strong></p>
        </div>
    `;
}

function renderHand(state) {
    const cardsDiv = document.querySelector('#handArea .cards');
    if (!cardsDiv) return;
    const hand = state.your_hand ?? [];
    cardsDiv.innerHTML = '';
    hand.forEach((card) => cardsDiv.appendChild(createHandCard(card)));
}

function createHandCard(card) {
    const wrapper = document.createElement('div');
    wrapper.className = 'hand-card';
    const img = document.createElement('img');
    img.src = `/static/cards/${card.valore}_di_${card.seme}.png`;
    img.alt = `${card.valore} di ${card.seme}`;
    wrapper.appendChild(img);
    return wrapper;
}

function validateBidInput(maxCards, forbiddenBid) {
    const input = document.getElementById('bidValue');
    const btn   = document.getElementById('confirmBidBtn');
    if (!input) return;
    const value   = clampBidValue(parseInt(input.value), maxCards);
    input.value   = value;
    if (btn) btn.disabled = (forbiddenBid !== null && value === forbiddenBid);
}

function clampBidValue(value, max) {
    if (isNaN(value) || value < 0) return 0;
    if (value > max) return max;
    return value;
}

function submitBid() {
    if (myPlayerIdx < 0) {
        showMessage('Connessione non pronta, riprova.', 'error');
        return;
    }
    const bid = readBidValue();
    if (bid === null) return;
    disableConfirmButton();
    socket.emit('place_bid', { bid });
}

function readBidValue() {
    const input = document.getElementById('bidValue');
    if (!input) return null;
    const bid = parseInt(input.value);
    if (isNaN(bid) || bid < 0) {
        showMessage('Inserisci un numero valido.', 'error');
        return null;
    }
    return bid;
}

function disableConfirmButton() {
    const btn = document.getElementById('confirmBidBtn');
    if (btn) btn.disabled = true;
}