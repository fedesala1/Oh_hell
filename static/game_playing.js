const socket      = io();
const gameId      = loadGameId();
let   myPlayerIdx = loadPlayerIdx();
let   redirecting = false;
let   boardFrozen = false;
let   state_last  = null;

if (gameId) sessionStorage.setItem(SESSION_KEYS.gameId, gameId);

socket.on('connect',    () => doRejoin());
socket.on('disconnect', () => showMessage('Connessione persa.', 'error'));
socket.on('error',      (data) => showMessage(data.message, 'error'));

if (socket.connected) setTimeout(doRejoin, 50);

socket.on('game_update', (state) => {
    if (redirecting) return;
    state_last = state;
    updatePlayerIdx(state);

    renderPlayers(state);
    equalizePlayerCards();
    renderTrump(state);
    renderHand(state);  // ← spostato qui, prima del check boardFrozen e del redirect

    if (state.fase !== 'playing') {
        redirecting = true;
        redirectToPhase(state.fase, gameId);
        return;
    }

    if (!boardFrozen) renderBoard(state);
    renderTurnMessage(state);
});

socket.on('trick_won', (data) => {
    const area = document.getElementById('boardArea');
    if (area && data.board_snapshot) {
        area.innerHTML = '';
        data.board_snapshot.forEach(([playerIdx, card]) => {
            const name = state_last?.players[playerIdx]?.name ?? `Giocatore ${playerIdx + 1}`;
            area.appendChild(createBoardCard(card, name));
        });
    }

    boardFrozen = true;
    setTimeout(() => {
        boardFrozen = false;
        if (area) area.innerHTML = '';
        showTrickMessage(data.vincitore_name);
    }, 1000);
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

function renderPlayers(state) {
    const area = document.getElementById('playersArea');
    if (!area) return;
    area.innerHTML = '';
    state.players.forEach((player, idx) => {
        area.appendChild(createPlayerCard(player, idx, state.current_player_idx));
    });
}

function createPlayerCard(player, idx, currentPlayerIdx) {
    const isYou  = idx === myPlayerIdx;
    const isTurn = idx === currentPlayerIdx;
    const classes = ['player-card', isYou ? 'you' : '', isTurn ? 'active' : '']
        .filter(Boolean).join(' ');
    const card = document.createElement('div');
    card.className = classes;
    card.innerHTML = `
        <h3>${escapeHtml(player.name)}${isYou ? ' <span class="you-badge">(Tu)</span>' : ''}</h3>
        <div class="player-stats">
            <div class="stat">Detto: <strong>${player.numero_detto ?? '?'}</strong></div>
            <div class="stat">Fatto: <strong>${player.mani_vinte}</strong></div>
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

function renderBoard(state) {
    const area = document.getElementById('boardArea');
    if (!area) return;

    const n = state.players.length;
    area.style.width = (n * 100 + (n - 1) * 20 + 60) + 'px';

    area.innerHTML = '';
    if (!state.board || state.board.length === 0) return;
    state.board.forEach(([playerIdx, card]) => {
        const name = state.players[playerIdx]?.name ?? `Giocatore ${playerIdx + 1}`;
        area.appendChild(createBoardCard(card, name));
    });
}

function createBoardCard(card, playerName) {
    const wrapper = document.createElement('div');
    wrapper.className = 'board-card-wrapper';
    const label = document.createElement('div');
    label.className = 'board-card-label';
    label.textContent = playerName;
    const cardDiv = document.createElement('div');
    cardDiv.className = 'board-card';
    cardDiv.appendChild(createCardImage(card));
    wrapper.appendChild(label);
    wrapper.appendChild(cardDiv);
    return wrapper;
}

function renderHand(state) {
    const cardsDiv = document.querySelector('#handArea .cards');
    if (!cardsDiv) return;
    const hand     = state.your_hand ?? [];
    const isMyTurn = state.current_player_idx === myPlayerIdx;
    const playable = isMyTurn
        ? getPlayableIndexes(hand, state.seme_comanda, state.briscola)
        : new Set();

    cardsDiv.innerHTML = '';
    if (hand.length === 0) return;

    hand.forEach((card, idx) => {
        const canPlay = playable.has(idx);
        cardsDiv.appendChild(createHandCard(card, idx, canPlay, isMyTurn));
    });
}

function createHandCard(card, idx, canPlay, isMyTurn) {
    const blocked = isMyTurn && !canPlay;
    const wrapper = document.createElement('div');
    wrapper.className = [
        'hand-card',
        canPlay  ? 'hand-card--playable' : '',
        blocked  ? 'hand-card--blocked'  : ''
    ].filter(Boolean).join(' ');
    attachCardInteraction(wrapper, idx, canPlay, isMyTurn);
    wrapper.appendChild(createCardImage(card));
    return wrapper;
}

function attachCardInteraction(element, idx, canPlay, isMyTurn) {
    if (canPlay) {
        element.onmouseover = () => { element.style.transform = 'translateY(-8px)'; };
        element.onmouseout  = () => { element.style.transform = ''; };
        element.onclick     = () => playCard(idx);
    } else if (isMyTurn) {
        element.onclick = () => showMessage('Devi seguire il seme o giocare briscola!', 'error');
    }
}

function createCardImage(card) {
    const img = document.createElement('img');
    img.src = `/static/cards/${card.valore}_di_${card.seme}.png`;
    img.alt = `${card.valore} di ${card.seme}`;
    return img;
}

function renderTurnMessage(state) {
    const msg = document.getElementById('turnMessage');
    if (!msg) return;
    const isMyTurn = state.current_player_idx === myPlayerIdx;
    msg.textContent = isMyTurn
        ? 'È il tuo turno!'
        : `Turno di ${state.players[state.current_player_idx]?.name ?? '?'}`;
    msg.style.color = isMyTurn ? '#4CAF50' : 'white';
}

function showTrickMessage(winnerName) {
    const msg = document.getElementById('boardMessageArea');
    if (!msg) return;
    msg.innerHTML = `<div class="message success">${escapeHtml(winnerName)} vince la mano!</div>`;
    setTimeout(() => { msg.innerHTML = ''; }, TRICK_MESSAGE_TIMEOUT_MS);
}

function playCard(cardIdx) {
    socket.emit('play_card', { card_idx: cardIdx });
}

function getPlayableIndexes(hand, semeComanda, briscola) {
    const all = new Set(hand.map((_, i) => i));
    if (!semeComanda) return all;

    const semeBriscola = briscola?.seme;
    const hasSeme      = hand.some(c => c.seme === semeComanda);
    if (!hasSeme) return all;

    return new Set(
        hand.reduce((acc, card, i) => {
            if (card.seme === semeComanda || card.seme === semeBriscola) acc.push(i);
            return acc;
        }, [])
    );
}

function equalizePlayerCards() {
    const cards = document.querySelectorAll('.player-card');
    cards.forEach(c => c.style.width = '');
    let maxW = 0;
    cards.forEach(c => maxW = Math.max(maxW, c.offsetWidth));
    cards.forEach(c => c.style.width = maxW + 'px');
}