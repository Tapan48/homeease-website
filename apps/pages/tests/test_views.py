from django.urls import reverse


def test_home_renders(client):
    response = client.get(reverse("pages:home"))

    assert response.status_code == 200
    assert "pages/home.html" in [t.name for t in response.templates]
    assert b"HOMEEASE" in response.content


def test_home_links_the_built_stylesheet(client):
    response = client.get(reverse("pages:home"))

    assert b"/static/css/site.css" in response.content


def test_home_rejects_post(client):
    assert client.post(reverse("pages:home")).status_code == 405
