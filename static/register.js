function registerUser() {
    const username = document.getElementById('username').value.trim();
    const password = document.getElementById('password').value;
    const confirmPassword = document.getElementById('confirmPassword').value;

    if (!username || !password || !confirmPassword) {
        showMessage('Compila tutti i campi', 'error');
        return;
    }

    if (password !== confirmPassword) {
        showMessage('Le password non coincidono', 'error');
        return;
    }

    if (password.length < 4) {
        showMessage('La password deve avere almeno 4 caratteri', 'error');
        return;
    }

    fetch('/api/register', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password })
    })
        .then((response) => response.json().then((body) => ({ status: response.status, body })))
        .then(({ status, body }) => {
            if (status === 200 && body.success) {
                window.location.href = '/login';
            } else {
                showMessage(body.message || 'Errore durante la registrazione', 'error');
            }
        })
        .catch(() => {
            showMessage('Errore di connessione al server', 'error');
        });
}