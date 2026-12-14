document.querySelector('#login-form').addEventListener('submit', async (event) => {
    event.preventDefault();
    const email = document.querySelector('#email').value;
    const password = document.querySelector('#password').value;
    const response =await fetch('/auth/session/login', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ email, password })
    });
    
    if (response.ok) {
        window.location.href = '/account';
    } else {
        const errorMessage = document.querySelector('#login-error');
        if (!errorMessage.hidden) {
            errorMessage.classList.remove('shake');
            // Force a reflow so consecutive failures restart the animation.
            void errorMessage.offsetWidth;
            errorMessage.classList.add('shake');
        }
        errorMessage.hidden = false;
    }
});