const socket = io(window.location.origin, {
    transports: ['websocket', 'polling']
});

let myPlayerIdx = null;
let currentGameId = null;

socket.on('connect', () => console.log('Connesso al server'));
socket.on('disconnect', () => showMessage('Connessione persa.', 'error'));
socket.on('error', (data) => showMessage(data.message, 'error'));

socket.on('game_created', (data) => handleGameEntry(data));
socket.on('game_joined',  (data) => handleGameEntry(data));

socket.on('tournament_created', (data) => {
    sessionStorage.setItem(SESSION_KEYS.playerName, LOGGED_USERNAME);
    sessionStorage.setItem('ohHellTournamentId', data.tournament_id);
    sessionStorage.setItem('ohHellTournamentCreator', 'true');
    window.location.href = '/tournament_lobby?tournament_id=' + data.tournament_id;
});

function handleGameEntry(data) {
    sessionStorage.setItem(SESSION_KEYS.playerName, LOGGED_USERNAME);
    sessionStorage.setItem(SESSION_KEYS.playerIdx,  data.player_idx);
    sessionStorage.setItem(SESSION_KEYS.gameId,     data.game_id);
    window.location.href = '/lobby?game_id=' + data.game_id;
}

function createGame() {
    const numPlayers = parseInt(document.getElementById('numPlayers').value);
    socket.emit('create_game', { num_players: numPlayers, player_name: LOGGED_USERNAME });
}

function joinGame() {
    const gameId = document.getElementById('gameIdInput').value.trim();
    if (!gameId) {
        showMessage('Inserisci un codice partita valido', 'error');
        return;
    }
    socket.emit('join_game', { game_id: gameId, player_name: LOGGED_USERNAME });
}

function createTournament() {
    const numPlayers = parseInt(document.getElementById('numPlayersTournament').value);
    socket.emit('create_tournament', { player_name: LOGGED_USERNAME, num_players: numPlayers });
}

socket.on('tournament_update', (data) => {
    console.log('tournament_update ricevuto:', data);
    sessionStorage.setItem(SESSION_KEYS.playerName, LOGGED_USERNAME);
    sessionStorage.setItem('ohHellTournamentId', data.tournament_id);
    window.location.href = '/tournament_lobby?tournament_id=' + data.tournament_id;
});

function joinTournament() {
    const tournamentId = document.getElementById('tournamentIdInput').value.trim();
    console.log('joinTournament chiamato, tournamentId:', tournamentId, 'playerName:', LOGGED_USERNAME);
    if (!tournamentId) {
        showMessage('Inserisci un codice torneo valido', 'error');
        return;
    }
    socket.emit('join_tournament', { tournament_id: tournamentId, player_name: LOGGED_USERNAME });
}

async function viewMyTournaments() {
    const area = document.getElementById('myTournamentsArea');
    const list = document.getElementById('myTournamentsList');
    area.classList.remove('hidden');
    list.innerHTML = 'Caricamento...';

    const res = await fetch('/api/my_tournaments');
    const tournaments = await res.json();

    if (tournaments.length === 0) {
        list.innerHTML = '<p style="opacity:0.7; text-align:center;">Nessun torneo trovato.</p>';
        return;
    }

    list.innerHTML = '';
    tournaments.forEach(t => {
        const div = document.createElement('div');
        div.className = 'player-card';
        div.style.marginTop = '10px';
        div.innerHTML = `
            <h3>${escapeHtml(t.name)}</h3>
            <div class="stat">Giocatori: ${t.players_count}/${t.num_players}</div>
            <button onclick="rejoinTournament('${t.tournament_id}')" style="margin-top:8px;">Entra</button>
        `;
        list.appendChild(div);
    });
}

function rejoinTournament(tournamentId) {
    sessionStorage.setItem('ohHellTournamentId', tournamentId);
    window.location.href = '/tournament_lobby?tournament_id=' + tournamentId;
}