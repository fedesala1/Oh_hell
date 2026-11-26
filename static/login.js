function loginUser() {
    const username = document.getElementById('username').value.trim();
    const password = document.getElementById('password').value;

    if (!username || !password) {
        showMessage('Inserisci nome utente e password', 'error');
        return;
    }

    fetch('/api/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password })
    })
        .then((response) => response.json().then((body) => ({ status: response.status, body })))
        .then(({ status, body }) => {
            if (status === 200 && body.success) {
                window.location.href = '/';
            } else {
                showMessage(body.message || 'Credenziali non valide', 'error');
            }
        })
        .catch(() => {
            showMessage('Errore di connessione al server', 'error');
        });
}