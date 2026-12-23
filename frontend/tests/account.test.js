const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { test } = require('node:test');
const vm = require('node:vm');

const script = readFileSync(`${__dirname}/../scripts/account.js`, 'utf8');
const user = { email: 'test@example.com', first_name: 'Test', last_name: 'User' };

async function setup(updateStatus = 200) {
    const elements = new Map();
    const requests = [];
    const logs = [];
    const errors = [];
    const getElement = id => {
        if (!elements.has(id)) {
            elements.set(id, {
                value: '', defaultValue: '', textContent: '', hidden: false,
                listeners: {},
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
        window: { location: { href: '/account' } },
        console: { log: (...args) => logs.push(args), error: error => errors.push(error) },
        fetch: async (url, options) => {
            requests.push({ url, options });
            return {
                status: options ? updateStatus : 200,
                ok: !options || updateStatus === 200,
                json: async () => options ? JSON.parse(options.body) : { ...user }
            };
        }
    });
    await new Promise(resolve => setImmediate(resolve));
    getElement('edit-profile-button').listeners.click();
    return { getElement, requests, logs, errors };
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
