const socket = io();
const gameId = loadGameId();
let myPlayerIdx = loadPlayerIdx();

const urlParams = new URLSearchParams(window.location.search);
const tournamentId = urlParams.get('tournament_id')
    || sessionStorage.getItem('ohHellTournamentId')
    || '';

document.addEventListener('DOMContentLoaded', () => {
    const mainBtn = document.getElementById('mainBtn');
    if (tournamentId && mainBtn) {
        mainBtn.textContent = 'Torna al Torneo';
        mainBtn.onclick = () => {
            window.location.href = '/tournament_lobby?tournament_id=' + tournamentId;
        };
    }
});

socket.on('connect', () => doRejoin());

socket.on('game_update', (state) => {
    if (state.fase !== 'game_end') return;
    renderFinalScores(state.players);

    if (tournamentId) {
        setTimeout(() => {
            window.location.href = '/tournament_lobby?tournament_id=' + tournamentId;
        }, 5000);
    }
});

socket.on('tournament_match_completed', (data) => {
    if (data.tournament_id === tournamentId) {
        window.location.href = '/tournament_lobby?tournament_id=' + tournamentId;
    }
});

function doRejoin() {
    if (!gameId || myPlayerIdx < 0) return;
    socket.emit('rejoin_lobby', { game_id: gameId, player_idx: myPlayerIdx });
}

function renderFinalScores(players) {
    const sorted = sortByScore(players);

    const banner = document.getElementById('winnerBanner');
    if (banner && sorted.length > 0) {
        const winner = sorted[0];
        banner.innerHTML = `🥇 Vince <strong>${escapeHtml(winner.name)}</strong> con ${winner.punti} punti!`;
    }

    const tbody = document.getElementById('scoresArea');
    if (!tbody) return;
    tbody.innerHTML = '';
    sorted.forEach((player, rank) => tbody.appendChild(createScoreRow(player, rank)));
}

function sortByScore(players) {
    return [...players]
        .map((player, idx) => ({ ...player, originalIdx: idx }))
        .sort((a, b) => b.punti - a.punti);
}

function createScoreRow(player, rank) {
    const isYou = player.originalIdx === myPlayerIdx;
    const medal = ['🥇', '🥈', '🥉'][rank] || `${rank + 1}.`;
    const tr = document.createElement('tr');
    if (isYou) tr.className = 'score-row--you';
    if (rank === 0) tr.classList.add('score-row--winner');

    const posTd = document.createElement('td');
    posTd.style.textAlign = 'center';
    posTd.textContent = medal;
    tr.appendChild(posTd);

    const nameTd = document.createElement('td');
    nameTd.innerHTML = escapeHtml(player.name) + (isYou ? ' <em>(Tu)</em>' : '');
    tr.appendChild(nameTd);

    const pointsTd = document.createElement('td');
    pointsTd.style.textAlign = 'center';
    pointsTd.innerHTML = `<strong>${player.punti}</strong>`;
    tr.appendChild(pointsTd);

    return tr;
}