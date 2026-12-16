from html.parser import HTMLParser
from urllib.parse import urljoin

import pytest
from fastapi.testclient import TestClient

from app.main import app


class AssetParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.urls: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        if tag == "script" and attributes.get("src"):
            self.urls.append(attributes["src"])
        elif tag == "link" and attributes.get("rel") == "stylesheet":
            href = attributes.get("href")
            if href and not href.startswith("https://"):
                self.urls.append(href)


@pytest.mark.parametrize(
    ("page", "title"), [("/login", "Login"), ("/account", "Account")]
)
def test_frontend_pages_load_their_local_assets(page: str, title: str) -> None:
    with TestClient(app) as client:
        response = client.get(page)
        assert response.status_code == 200
        assert f"<title>{title}</title>" in response.text
        parser = AssetParser()
        parser.feed(response.text)
        assert len(parser.urls) >= 2
        for asset in parser.urls:
            asset_response = client.get(urljoin(str(response.url), asset))
            assert asset_response.status_code == 200, asset


def test_account_api_is_separate_from_page() -> None:
    with TestClient(app) as client:
        response = client.get("/api/account/")
        assert response.status_code == 200
        assert response.json() == {"message": "Account details"}
