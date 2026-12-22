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
        document.getElementById('account-first-name-title').textContent = user.first_name;
        document.getElementById('account-email').textContent = user.email;
        document.getElementById('account-full-name').textContent = user.first_name + ' ' + user.last_name;
        document.getElementById('email').value = user.email;
        document.getElementById('account-first-name').value = user.first_name;
        document.getElementById('account-last-name').value = user.last_name;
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

    const changePasswordButton = document.querySelector('#change-password-button');
    changePasswordButton.hidden = !changePasswordButton.hidden;
});

// TODO: fix async for unedited fields submission
document.querySelector('#account-editable-info').addEventListener('submit', async (event) => {
    event.preventDefault();
    // Check each field to see if it changed
    const changedFields = {};
    const email = document.getElementById('email').value;
    const firstName = document.getElementById('account-first-name').value;
    const lastName = document.getElementById('account-last-name').value;
    if (email !== document.getElementById('account-email').textContent) {
        changedFields.email = email;
    }
    if (firstName !== document.getElementById('account-first-name').textContent) {
        changedFields.first_name = firstName;
    }
    if (lastName !== document.getElementById('account-last-name').textContent) {
        changedFields.last_name = lastName;
    }
    if (Object.keys(changedFields).length === 0) {
        const form = document.querySelector('#account-editable-info');
        form.hidden = !form.hidden;
        const editButton = document.querySelector('#edit-profile-button');
        editButton.hidden = !editButton.hidden;
        const nonEditableInfo = document.querySelector('#account-non-editable-info');
        nonEditableInfo.hidden = !nonEditableInfo.hidden;
        const changePasswordButton = document.querySelector('#change-password-button');
        changePasswordButton.hidden = !changePasswordButton.hidden;
        return;
    }
    

    // Submit the changed fields to the server
});