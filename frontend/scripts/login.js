let loginPending = false;

function showLoginError(message) {
    const errorMessage = document.querySelector('#login-error');
    errorMessage.textContent = message;
    if (!errorMessage.hidden) {
        errorMessage.classList.remove('shake');
        // Force a reflow so consecutive failures restart the animation.
        void errorMessage.offsetWidth;
        errorMessage.classList.add('shake');
    }
    errorMessage.hidden = false;
}

document.querySelector('#login-form').addEventListener('submit', async (event) => {
    event.preventDefault();
    if (loginPending) {
        return;
    }

    loginPending = true;
    const loginButton = document.querySelector('#login-button');
    loginButton.disabled = true;
    document.querySelector('#login-error').hidden = true;

    try {
        const email = document.querySelector('#email').value;
        const password = document.querySelector('#password').value;
        const response = await fetch('/auth/session/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ email, password })
        });

        if (response.ok) {
            window.location.href = '/account';
            return;
        }

        if (response.status === 401) {
            showLoginError('Email or password are incorrect. Please try again.');
        } else {
            showLoginError('The server could not complete sign-in. Please try again.');
        }
    } catch (error) {
        console.error(error);
        showLoginError('Unable to reach the server. Check your connection and try again.');
    } finally {
        loginPending = false;
        loginButton.disabled = false;
    }
});