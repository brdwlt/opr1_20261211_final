
from fastapi.testclient import TestClient
from shorturl_app import app

def test_shorten_and_redirect(tmp_path,monkeypatch):
  monkeypatch.setenv(
    "DB_PATH",
    str(tmp_path / "shorturl.db")
  )

  monkeypatch.setenv(
    "BASE_URL",
    "http://localhost:8001"
  )

  with TestClient(app) as client:
    response=client.post(
      "/shorten",
      json={"url": "https://example.com/"}
    )

    assert response.status_code== 201

    data = response.json()
    short_id= data["short_id"]

    assert len(short_id) == 8

    assert data["short_url"] == (
      f"http://localhost:8001/{short_id}"
    )

    # инфа о ссылке
    response=client.get(f"/stats/{short_id}")

    assert response.status_code== 200
    assert response.json()["full_url"] == (
      "https://example.com/"
    )

    #проверяем редирект
    response=client.get(
      f"/{short_id}",
      follow_redirects=False
    )

    assert response.status_code== 307
    assert response.headers["location"] == (
      "https://example.com/"
    )

def test_invalid_url(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH",str(tmp_path / "shorturl.db"))

    with TestClient(app) as client:
        response = client.post(
            "/shorten",
            json={"url": "invalid-url"}
        )

        assert response.status_code == 422


def test_missing_url(tmp_path,monkeypatch):
  monkeypatch.setenv("DB_PATH",str(tmp_path / "shorturl.db"))

  with TestClient(app) as client:
    response=client.get("/stats/does-not-exist")
    assert response.status_code== 404

    response=client.get("/does-not-exist")
    assert response.status_code== 404

def test_url_persistence(tmp_path, monkeypatch):
    monkeypatch.setenv(
        "DB_PATH",
        str(tmp_path / "shorturl.db")
    )

    with TestClient(app) as client:
        response = client.post(
            "/shorten",
            json={"url": "https://example.com/"}
        )

        assert response.status_code == 201
        short_id= response.json()["short_id"]

    # снова запускаем приложение с той же базой
    with TestClient(app) as client:
        response = client.get(f"/stats/{short_id}")

        assert response.status_code == 200
        assert response.json()["full_url"] == (
            "https://example.com/"
        )

