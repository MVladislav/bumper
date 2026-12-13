"""Tests for bumper/web/plugins/api/pim/consumable.py"""

from aiohttp.test_utils import TestClient
import pytest

from bumper.web.hosts import pim_host
from tests.web.helpers import get_json, post_json

_CONSUMABLE_TYPES = ["sideBrush", "brush", "heap", "dustBag", "oneTimeCloth", "unitCare", "dModule"]
_N8_CONSUMABLE_TYPES = ["sideBrush", "brush", "heap", "unitCare"]


@pytest.mark.usefixtures("clean_database")
async def test_get_purchase_url_lists_every_consumable(webserver_client: TestClient) -> None:
    """The purchase endpoint answers with one entry per consumable type."""
    status, body = await get_json(webserver_client, "/api/pim/consumable/getPurchaseUrl")
    assert status == 200
    assert body["code"] == 0
    assert body["msg"] == "success"
    entries = body["data"]
    assert [entry["type"] for entry in entries] == _CONSUMABLE_TYPES
    for entry in entries:
        assert entry["icon"].startswith(f"https://{pim_host()}/api/pim/file/get/")
        assert entry["url"] == ""
        assert entry["paramType"] == "URL"
        assert entry["hasLifeSpan"] == 0
        assert entry["desc"]["images"]
        assert entry["desc"]["content"]


@pytest.mark.usefixtures("clean_database")
async def test_get_purchase_url_is_served_for_post_too(webserver_client: TestClient) -> None:
    """The view answers with the same list for any method."""
    status, body = await post_json(webserver_client, "/api/pim/consumable/getPurchaseUrl")
    assert status == 200
    assert body["code"] == 0
    assert [entry["type"] for entry in body["data"]] == _CONSUMABLE_TYPES


@pytest.mark.usefixtures("clean_database")
async def test_get_purchase_url_returns_only_the_components_of_the_model(webserver_client: TestClient) -> None:
    """A DEEBOT N8 gets only the components it has."""
    status, body = await post_json(
        webserver_client,
        "/api/pim/consumable/getPurchaseUrl",
        json={"cid": "ty84oi"},
    )
    assert status == 200
    assert body["code"] == 0
    assert [entry["type"] for entry in body["data"]] == _N8_CONSUMABLE_TYPES


@pytest.mark.usefixtures("clean_database")
async def test_get_purchase_url_reads_the_model_from_the_query(webserver_client: TestClient) -> None:
    """A model passed in the query limits the catalogue too."""
    async with webserver_client.get("/api/pim/consumable/getPurchaseUrl", params={"cid": "ty84oi"}) as response:
        body = await response.json()
    assert response.status == 200
    assert [entry["type"] for entry in body["data"]] == _N8_CONSUMABLE_TYPES


@pytest.mark.usefixtures("clean_database")
async def test_get_purchase_url_keeps_the_full_catalogue_for_an_unknown_model(webserver_client: TestClient) -> None:
    """An unknown model keeps the full catalogue."""
    status, body = await post_json(
        webserver_client,
        "/api/pim/consumable/getPurchaseUrl",
        json={"cid": "unknown"},
    )
    assert status == 200
    assert [entry["type"] for entry in body["data"]] == _CONSUMABLE_TYPES
