async function loadAccount() {
    try {
        const response = await fetch('/auth/session');
        if (response.status === 401) {
            window.location.href = '/login';
            return;
        }
        if (!response.ok) {
            throw new Error(`Failed to load account information: ${response.status}`);
        }
        const user = await response.json();
        document.getElementById('account-first-name').textContent = user.first_name;
        document.getElementById('account-email').textContent = user.email;
        document.getElementById('account-full-name').textContent = user.first_name + ' ' + user.last_name;
    } catch (error) {
        console.error(error);
    }
}

loadAccount();
