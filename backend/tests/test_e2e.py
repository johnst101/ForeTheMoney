"""End-to-end sign-in and session tests: a real browser against a real server.

The server uses a temporary SQLite database, so development data is never touched.
Outages are simulated by intercepting requests in the browser.
"""

import socket
import threading
import time
from collections.abc import Iterator
from dataclasses import replace
from datetime import datetime, timedelta, timezone

import httpx
import pytest
import uvicorn
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.database import Base, get_db
from app.main import app
from app.routes import auth
from app.utils.security import create_jwt_token

playwright_api = pytest.importorskip(
    "playwright.sync_api", reason="install backend/requirements-dev.txt"
)
expect = playwright_api.expect

EMAIL = "golfer@example.com"
PASSWORD = "password123"
CREDENTIAL_ERROR = "Email or password are incorrect. Please try again."


@pytest.fixture
def base_url(tmp_path, monkeypatch: pytest.MonkeyPatch) -> Iterator[str]:
    """Serve the app on a free local port with one registered user."""
    engine = create_engine(
        f"sqlite:///{tmp_path / 'e2e.db'}", connect_args={"check_same_thread": False}
    )
    session_factory = sessionmaker(autoflush=False, autocommit=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    monkeypatch.setitem(app.dependency_overrides, get_db, override_get_db)

    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    url = f"http://127.0.0.1:{sock.getsockname()[1]}"
    # The CSRF origin check must expect the address the browser actually uses.
    monkeypatch.setattr(auth, "settings", replace(auth.settings, app_origin=url))

    server = uvicorn.Server(uvicorn.Config(app, log_level="warning"))
    thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
    thread.start()
    try:
        deadline = time.monotonic() + 10
        while not server.started:
            assert thread.is_alive() and time.monotonic() < deadline, "server did not start"
            time.sleep(0.01)

        httpx.post(
            f"{url}/auth/register",
            json={
                "email": EMAIL,
                "password": PASSWORD,
                "first_name": "Pat",
                "last_name": "Golfer",
            },
        ).raise_for_status()
        yield url
    finally:
        server.should_exit = True
        thread.join(timeout=10)
        sock.close()
        engine.dispose()


@pytest.fixture(scope="module")
def browser():
    with playwright_api.sync_playwright() as playwright:
        chromium = playwright.chromium.launch()
        yield chromium
        chromium.close()


@pytest.fixture
def context(browser, base_url: str):
    """An isolated cookie jar; tabs opened from it share the session."""
    browser_context = browser.new_context(base_url=base_url)
    # Web fonts are irrelevant here and would make the tests depend on the internet.
    browser_context.route("https://fonts.googleapis.com/**", lambda route: route.abort())
    yield browser_context
    browser_context.close()


def submit_login(page, email: str = EMAIL, password: str = PASSWORD) -> None:
    page.get_by_label("Email:").fill(email)
    page.get_by_label("Password:").fill(password)
    page.get_by_role("button", name="Login").click()


def sign_in(page) -> None:
    page.goto("/login")
    submit_login(page)
    expect_account(page)


def expect_account(page) -> None:
    expect(page).to_have_url("/account")
    expect(page.locator("#account-full-name")).to_have_text("Pat Golfer")


def test_session_lifecycle_across_refresh_tabs_and_sign_out(context):
    page = context.new_page()

    page.goto("/account")
    expect(page).to_have_url("/login")

    sign_in(page)
    [cookie] = context.cookies()
    assert cookie["httpOnly"]
    assert page.evaluate("document.cookie") == ""

    page.reload()
    expect_account(page)

    second_tab = context.new_page()
    second_tab.goto("/account")
    expect_account(second_tab)

    page.get_by_role("button", name="Sign Out").click()
    expect(page).to_have_url("/login")
    assert context.cookies() == []

    second_tab.reload()
    expect(second_tab).to_have_url("/login")

    page.go_back()
    expect(page).to_have_url("/login")
    expect(page.get_by_text("Pat Golfer")).to_have_count(0)


def test_credential_errors_are_identical_and_allow_another_attempt(context):
    page = context.new_page()
    page.goto("/login")
    error = page.locator("#login-error")

    for email, password in (
        (EMAIL, "wrong-password"),
        ("nobody@example.com", PASSWORD),
        (EMAIL, "123456789"),
        (EMAIL, "a" * 65),
        (EMAIL, "😀" * 20),  # 20 characters, 80 UTF-8 bytes
    ):
        with page.expect_response("**/auth/session/login"):
            submit_login(page, email, password)
        expect(error).to_have_text(CREDENTIAL_ERROR)
        assert context.cookies() == []

    submit_login(page)
    expect_account(page)


def test_multi_byte_password_signs_in_on_page(context, base_url: str):
    password = "😀" * 20  # 20 characters, 80 UTF-8 bytes
    httpx.post(
        f"{base_url}/auth/register",
        json={
            "email": "emoji@example.com",
            "password": password,
            "first_name": "Pat",
            "last_name": "Golfer",
        },
    ).raise_for_status()

    page = context.new_page()
    page.goto("/login")
    submit_login(page, email="emoji@example.com", password=password)
    expect_account(page)


def test_server_and_network_failures_on_sign_in_are_distinct(context):
    page = context.new_page()
    page.goto("/login")
    error = page.locator("#login-error")
    login_route = "**/auth/session/login"

    page.route(login_route, lambda route: route.fulfill(status=500))
    submit_login(page)
    expect(error).to_have_text("The server could not complete sign-in. Please try again.")

    page.unroute(login_route)
    page.route(login_route, lambda route: route.abort())
    submit_login(page)
    expect(error).to_have_text(
        "Unable to reach the server. Check your connection and try again."
    )

    page.unroute(login_route)
    submit_login(page)
    expect_account(page)


def test_unreachable_server_offers_retry_without_losing_the_session(context):
    page = context.new_page()
    sign_in(page)
    session_route = "**/auth/session"
    page.route(session_route, lambda route: route.abort())

    page.reload()
    dialog = page.get_by_role("alertdialog", name="Unable to load account")
    expect(dialog).to_be_visible()
    expect(page).to_have_url("/account")

    page.unroute(session_route)
    dialog.get_by_role("button", name="Retry").click()

    expect(dialog).to_be_hidden()
    expect_account(page)


def test_failed_sign_out_keeps_the_session_until_retry_succeeds(context):
    page = context.new_page()
    sign_in(page)
    logout_route = "**/auth/session/logout"
    page.route(logout_route, lambda route: route.abort())

    page.get_by_role("button", name="Sign Out").click()
    dialog = page.get_by_role("alertdialog", name="Unable to sign out")
    expect(dialog).to_be_visible()
    assert len(context.cookies()) == 1

    page.unroute(logout_route)
    dialog.get_by_role("button", name="Retry").click()

    expect(page).to_have_url("/login")
    assert context.cookies() == []


@pytest.mark.parametrize("action", ["reload", "save"])
def test_expired_session_returns_to_sign_in(context, base_url: str, action: str):
    page = context.new_page()
    sign_in(page)
    expired_token = create_jwt_token(
        {"user_id": 1, "exp": datetime.now(timezone.utc) - timedelta(seconds=1)},
        auth.SECRET_KEY,
        auth.ALGORITHM,
    )
    context.add_cookies(
        [{"name": auth.SESSION_COOKIE_NAME, "value": expired_token, "url": base_url}]
    )

    if action == "reload":
        page.reload()
    else:
        page.get_by_role("button", name="Edit Profile").click()
        page.locator("#account-first-name").fill("Changed")
        page.get_by_role("button", name="Save Changes").click()

    expect(page).to_have_url("/login")
