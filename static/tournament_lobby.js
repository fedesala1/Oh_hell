const socket = io();
const urlParams = new URLSearchParams(window.location.search);
const tournamentId = urlParams.get('tournament_id') || sessionStorage.getItem('ohHellTournamentId');

document.getElementById('tournamentIdCode').textContent = tournamentId;

socket.on('connect', () => {
    sessionStorage.setItem(SESSION_KEYS.playerName, LOGGED_USERNAME);
    
    // Prova a fare rejoin; il server risponderà con tournament_update
    // Se il giocatore non è nella lista, il client farà join
    socket.emit('rejoin_tournament', { tournament_id: tournamentId });
});

socket.on('tournament_update', (data) => {
    // Se non sono ancora nella lista giocatori, faccio join vero
    if (!data.players.includes(LOGGED_USERNAME)) {
        socket.emit('join_tournament', { 
            tournament_id: tournamentId, 
            player_name: LOGGED_USERNAME 
        });
        return; // aspetto il prossimo tournament_update
    }
    renderTournamentLobby(data);
});

socket.on('disconnect', () => showMessage('Connessione persa.', 'error'));
socket.on('error', (data) => showMessage(data.message, 'error'));

socket.on('tournament_update', (data) => {
    renderTournamentLobby(data);
});

function renderTournamentLobby(tournament) {
    if (tournament.matches && tournament.matches.length > 0) {
        const codeDisplay = document.querySelector('.game-id-display');
        if (codeDisplay) codeDisplay.style.display = 'none';
    }
    const area = document.getElementById('playersArea');
    if (!area) return;
    area.innerHTML = '';
    tournament.players.forEach(playerName => {
        const div = document.createElement('div');
        div.className = 'player-card';
        div.innerHTML = `<h3>${escapeHtml(playerName)}</h3>`;
        area.appendChild(div);
    });

    const waiting = document.getElementById('waitingMessage');
    if (waiting) {
        waiting.textContent = tournament.is_full
            ? 'Tutti i partecipanti sono connessi!'
            : `In attesa dei partecipanti... (${tournament.players.length}/${tournament.num_players})`;
    }

    const currentPlayerName = sessionStorage.getItem(SESSION_KEYS.playerName) 
        || LOGGED_USERNAME 
        || DEFAULT_PLAYER_NAME;

    if (tournament.matches && tournament.matches.length > 0) {
        renderMatches(tournament.matches, tournament.tournament_id, currentPlayerName);
    }
}

function renderMatches(matches, tournamentId, currentPlayerName) {
    const matchesArea = document.getElementById('matchesArea');
    const matchesList = document.getElementById('matchesList');
    if (!matchesArea || !matchesList) return;

    matchesArea.style.display = 'block';
    matchesList.innerHTML = '';

    const firstIncomplete = matches.find(m => !m.completed);

    matches.forEach((match, idx) => {
        const isFirst = match === firstIncomplete;
        const isAssigned = match.players.includes(currentPlayerName);
        const canEnter = isFirst && isAssigned;

        const div = document.createElement('div');
        div.className = 'player-card';
        div.style.marginBottom = '10px';
        div.innerHTML = `
            <h3>Match ${idx + 1} ${match.completed ? '✓' : ''}</h3>
            <div class="player-stats">
                ${match.players.map(p => `<div class="stat">${escapeHtml(p)}</div>`).join('')}
            </div>
            ${canEnter ? `<button onclick="enterMatch('${tournamentId}')" style="margin-top:10px;">Enter Match</button>` : ''}
        `;
        matchesList.appendChild(div);
    });

    const standingsBtn = document.createElement('button');
    standingsBtn.className = 'secondary';
    standingsBtn.style.marginTop = '20px';
    standingsBtn.textContent = '📊 Classifica';
    standingsBtn.onclick = () => {
        window.location.href = '/tournament_standings/' + tournamentId;
    };
    matchesList.appendChild(standingsBtn);
}

socket.on('match_ready', (data) => {
    sessionStorage.removeItem(SESSION_KEYS.playerIdx);
    sessionStorage.setItem(SESSION_KEYS.gameId, data.game_id);
    sessionStorage.setItem('ohHellTournamentId', tournamentId);
    window.location.href = `/lobby?game_id=${data.game_id}&tournament_id=${tournamentId}`;
});

function enterMatch(tournamentId) {
    socket.emit('enter_tournament_match', { 
        tournament_id: tournamentId,
        player_name: LOGGED_USERNAME
    });
}