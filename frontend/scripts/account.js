let sessionCheckPending = false;

async function loadAccount() {
    if (sessionCheckPending) {
        return;
    }

    sessionCheckPending = true;
    const sessionError = document.getElementById('account-session-error');
    const retryButton = document.getElementById('retry-account-load');
    retryButton.disabled = true;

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
        updateAccountInfo(user);
        sessionError.hidden = true;
    } catch (error) {
        console.error(error);
        sessionError.hidden = false;
        retryButton.disabled = false;
        retryButton.focus();
    } finally {
        sessionCheckPending = false;
        retryButton.disabled = false;
    }
}

function updateAccountInfo(user) {
    document.getElementById('account-first-name-title').textContent = user.first_name;
    document.getElementById('account-email').textContent = user.email;
    document.getElementById('account-full-name').textContent = user.first_name + ' ' + user.last_name;
    for (const [id, value] of [
        ['email', user.email],
        ['account-first-name', user.first_name],
        ['account-last-name', user.last_name]
    ]) {
        const input = document.getElementById(id);
        input.value = value;
        input.defaultValue = value;
    }
}

async function submitChangedFields(profile) {
    const response = await fetch('/auth/session/update', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(profile)
    });
    if (!response.ok) {
        throw new Error(`Failed to update account information: ${response.status}`);
    }
    return response.json();
}

function setEditingProfile(editing) {
    document.querySelector('#account-editable-info').hidden = !editing;
    document.querySelector('#edit-profile-button').hidden = editing;
    document.querySelector('#account-non-editable-info').hidden = editing;
    document.querySelector('#change-password-button').hidden = !editing;
}

loadAccount();

document.querySelector('#retry-account-load').addEventListener('click', loadAccount);

// Start editing profile functionality
document.querySelector('#edit-profile-button').addEventListener('click', () => {
    setEditingProfile(true);
});

// Save profile changes functionality (doesn't include password changes)
document.querySelector('#account-editable-info').addEventListener('submit', async (event) => {
    event.preventDefault();
    const errorMessage = document.getElementById('account-save-error');
    errorMessage.hidden = true;
    // Check each field to see if it changed
    const changedFields = {};
    const email = document.getElementById('email').value;
    const firstName = document.getElementById('account-first-name').value;
    const lastName = document.getElementById('account-last-name').value;
    if (email !== document.getElementById('account-email').textContent) {
        changedFields.email = email;
        console.log(`Email changed to: ${email}`);
    }
    if (firstName !== document.getElementById('account-first-name').defaultValue) {
        changedFields.first_name = firstName;
        console.log(`First name changed to: ${firstName}`);
    }
    if (lastName !== document.getElementById('account-last-name').defaultValue) {
        changedFields.last_name = lastName;
        console.log(`Last name changed to: ${lastName}`);
    }
    if (Object.keys(changedFields).length === 0) {
        console.log('No fields changed');
        setEditingProfile(false);
    } else {
        console.log('Submitting changed fields:', changedFields);
        const saveButton = document.getElementById('save-profile-changes');
        saveButton.disabled = true;
        try {
            // The update endpoint requires the complete profile, not just changed fields.
            const user = await submitChangedFields({
                email, first_name: firstName, last_name: lastName
            });
            updateAccountInfo(user);
            setEditingProfile(false);
        } catch (error) {
            console.error(error);
            errorMessage.textContent = 'Unable to save profile changes. Please try again.';
            errorMessage.hidden = false;
        } finally {
            saveButton.disabled = false;
        }
    }
});

// Start change password functionality
document.querySelector('#change-password-button').addEventListener('click', () => {
    const button = document.getElementById('change-password-button');
    button.hidden = true;
    const changePasswordForm = document.getElementById('change-password-form');
    changePasswordForm.hidden = false;
    // TODO: complete the functionality if password data is entered
});