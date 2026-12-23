const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { test } = require('node:test');
const vm = require('node:vm');

const script = readFileSync(`${__dirname}/../scripts/account.js`, 'utf8');
const user = { email: 'test@example.com', first_name: 'Test', last_name: 'User' };

async function setup(updateStatus = 200, sessionOutcomes = [{ status: 200 }]) {
    const elements = new Map();
    const requests = [];
    const logs = [];
    const errors = [];
    const windowLocation = { href: '/account' };
    let focusedId = null;
    const getElement = id => {
        if (!elements.has(id)) {
            elements.set(id, {
                value: '', defaultValue: '', textContent: '',
                hidden: ['account-session-error', 'account-save-error'].includes(id),
                listeners: {},
                focus() { focusedId = id; },
                addEventListener(event, handler) { this.listeners[event] = handler; }
            });
        }
        return elements.get(id);
    };
    vm.runInNewContext(script, {
        document: {
            getElementById: getElement,
            querySelector: selector => getElement(selector.slice(1))
        },
        window: { location: windowLocation },
        console: { log: (...args) => logs.push(args), error: error => errors.push(error) },
        fetch: async (url, options) => {
            requests.push({ url, options });
            if (!options) {
                const outcome = sessionOutcomes[Math.min(requests.length - 1, sessionOutcomes.length - 1)];
                if (outcome.error) {
                    throw outcome.error;
                }
                return {
                    status: outcome.status,
                    ok: outcome.status === 200,
                    json: async () => ({ ...user })
                };
            }
            return {
                status: updateStatus,
                ok: updateStatus === 200,
                json: async () => JSON.parse(options.body)
            };
        }
    });
    await new Promise(resolve => setImmediate(resolve));
    getElement('edit-profile-button').listeners.click();
    return { getElement, requests, logs, errors, windowLocation, focusedId: () => focusedId };
}

test('saving a changed name submits the form and refreshes the profile', async () => {
    const { getElement, requests, logs } = await setup();
    getElement('account-last-name').value = 'Changed';
    let prevented = false;
    const submit = getElement('account-editable-info').listeners.submit;
    assert.equal(typeof submit, 'function', 'submit handler belongs on the form');
    await submit({ preventDefault() { prevented = true; } });
    assert.ok(prevented);
    assert.equal(requests.length, 2);
    assert.equal(requests[1].url, '/auth/session/update');
    assert.equal(requests[1].options.method, 'POST');
    assert.deepEqual(JSON.parse(requests[1].options.body), { ...user, last_name: 'Changed' });
    assert.ok(logs.length > 0);
    assert.equal(getElement('account-full-name').textContent, 'Test Changed');
    assert.equal(getElement('account-editable-info').hidden, true);
    getElement('edit-profile-button').listeners.click();
    await submit({ preventDefault() {} });
    assert.equal(requests.length, 2, 'saved values become the comparison baseline');
});

test('saving unchanged fields closes editing without an update request', async () => {
    const { getElement, requests, logs } = await setup();
    const submit = getElement('account-editable-info').listeners.submit;
    assert.equal(typeof submit, 'function');
    await submit({ preventDefault() {} });
    assert.equal(requests.length, 1);
    assert.equal(getElement('account-editable-info').hidden, true);
    assert.ok(logs.some(args => args[0] === 'No fields changed'));
});

test('failed saves retain edits and show an error', async () => {
    const { getElement, errors } = await setup(500);
    getElement('email').value = 'changed@example.com';
    const submit = getElement('account-editable-info').listeners.submit;
    assert.equal(typeof submit, 'function');
    await submit({ preventDefault() {} });
    assert.equal(getElement('account-editable-info').hidden, false);
    assert.equal(getElement('email').value, 'changed@example.com');
    assert.equal(getElement('account-email').textContent, user.email);
    assert.equal(getElement('account-save-error').hidden, false);
    assert.equal(errors.length, 1);
});

test('invalid session returns to the login page', async () => {
    const { getElement, requests, windowLocation } = await setup(200, [{ status: 401 }]);
    assert.equal(requests.length, 1);
    assert.equal(getElement('account-session-error').hidden, true);
    assert.equal(windowLocation.href, '/login');
});

test('session server failures offer a retry without signing out', async () => {
    const { getElement, requests, windowLocation, focusedId } = await setup(200, [
        { status: 503 },
        { status: 200 }
    ]);
    assert.equal(getElement('account-session-error').hidden, false);
    assert.equal(focusedId(), 'retry-account-load');
    assert.equal(windowLocation.href, '/account');

    await getElement('retry-account-load').listeners.click();

    assert.equal(requests.length, 2);
    assert.equal(getElement('account-session-error').hidden, true);
    assert.equal(getElement('account-email').textContent, user.email);
});

test('session network failures offer a retry without signing out', async () => {
    const networkError = new Error('Network unavailable');
    const { getElement, errors } = await setup(200, [
        { error: networkError },
        { status: 200 }
    ]);
    assert.equal(getElement('account-session-error').hidden, false);
    assert.deepEqual(errors, [networkError]);

    await getElement('retry-account-load').listeners.click();

    assert.equal(getElement('account-session-error').hidden, true);
    assert.equal(errors.length, 1);
});

test('retrying keeps the overlay visible until the session loads', async () => {
    const { getElement } = await setup(200, [
        { status: 503 },
        { status: 503 },
        { status: 200 }
    ]);
    const overlay = getElement('account-session-error');
    const retry = getElement('retry-account-load').listeners.click;

    const pendingRetry = retry();
    assert.equal(overlay.hidden, false, 'overlay stays visible while retrying');
    await pendingRetry;
    assert.equal(overlay.hidden, false, 'overlay stays visible after another failure');

    await retry();
    assert.equal(overlay.hidden, true);
});
