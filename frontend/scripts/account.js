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
        document.getElementById('email').value = user.email;
        document.getElementById('full_name').value = user.first_name + ' ' + user.last_name;
    } catch (error) {
        console.error(error);
    }
}

loadAccount();

document.querySelector('#edit-profile-button').addEventListener('click', () => {
    const form = document.querySelector('#account-editable-info');
    form.hidden = !form.hidden;

    const editButton = document.querySelector('#edit-profile-button');
    editButton.hidden = !editButton.hidden;

    const nonEditableInfo = document.querySelector('#account-non-editable-info');
    nonEditableInfo.hidden = !nonEditableInfo.hidden;
});

document.querySelector('#account-editable-info').addEventListener('submit', (event) => {
    event.preventDefault();
    // Add logic to save profile changes here
});