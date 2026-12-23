const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { test } = require('node:test');
const vm = require('node:vm');

const script = readFileSync(`${__dirname}/../scripts/login.js`, 'utf8');

function createElement() {
    const classes = new Set();
    return {
        value: '',
        textContent: '',
        hidden: true,
        disabled: false,
        offsetWidth: 1,
        listeners: {},
        classList: {
            add: className => classes.add(className),
            remove: className => classes.delete(className),
            contains: className => classes.has(className)
        },
        addEventListener(event, handler) {
            this.listeners[event] = handler;
        }
    };
}

async function setup(fetch) {
    const elements = new Map();
    const errors = [];
    const getElement = id => {
        if (!elements.has(id)) {
            elements.set(id, createElement());
        }
        return elements.get(id);
    };
    const windowLocation = { href: '/login' };
    vm.runInNewContext(script, {
        document: {
            querySelector: selector => getElement(selector.slice(1))
        },
        window: { location: windowLocation },
        console: { error: error => errors.push(error) },
        fetch
    });
    return { getElement, errors, windowLocation };
}

function submit(getElement) {
    let prevented = false;
    const result = getElement('login-form').listeners.submit({
        preventDefault() {
            prevented = true;
        }
    });
    assert.equal(prevented, true);
    return result;
}

test('only one login request runs while a submission is pending', async () => {
    let resolveRequest;
    let requestCount = 0;
    const pendingResponse = new Promise(resolve => {
        resolveRequest = resolve;
    });
    const { getElement } = await setup(async () => {
        requestCount += 1;
        return pendingResponse;
    });

    const firstSubmission = submit(getElement);
    await submit(getElement);

    assert.equal(requestCount, 1);
    assert.equal(getElement('login-button').disabled, true);

    resolveRequest({ status: 401, ok: false });
    await firstSubmission;
    assert.equal(getElement('login-button').disabled, false);
});

test('invalid credentials show the credential error', async () => {
    const { getElement } = await setup(async () => ({ status: 401, ok: false }));

    await submit(getElement);

    assert.equal(getElement('login-error').hidden, false);
    assert.equal(
        getElement('login-error').textContent,
        'Email or password are incorrect. Please try again.'
    );
});

test('server failures show a server error', async () => {
    const { getElement } = await setup(async () => ({ status: 503, ok: false }));

    await submit(getElement);

    assert.equal(getElement('login-error').hidden, false);
    assert.equal(
        getElement('login-error').textContent,
        'The server could not complete sign-in. Please try again.'
    );
});

test('network failures show a connection error and restore the button', async () => {
    const networkError = new Error('Network unavailable');
    const { getElement, errors } = await setup(async () => {
        throw networkError;
    });

    await submit(getElement);

    assert.equal(getElement('login-error').hidden, false);
    assert.equal(
        getElement('login-error').textContent,
        'Unable to reach the server. Check your connection and try again.'
    );
    assert.equal(getElement('login-button').disabled, false);
    assert.deepEqual(errors, [networkError]);
});

test('successful sign-in navigates to the account page', async () => {
    const { getElement, windowLocation } = await setup(async () => ({
        status: 200,
        ok: true
    }));

    await submit(getElement);

    assert.equal(windowLocation.href, '/account');
});

test('repeated failures keep the error visible and shake it', async () => {
    const { getElement } = await setup(async () => ({ status: 503, ok: false }));

    await submit(getElement);
    assert.equal(getElement('login-error').classList.contains('shake'), false);

    await submit(getElement);

    assert.equal(getElement('login-error').hidden, false);
    assert.equal(getElement('login-error').classList.contains('shake'), true);
});
