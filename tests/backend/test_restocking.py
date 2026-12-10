"""
Tests for restocking API endpoints.
"""
from datetime import datetime, timedelta

import pytest

import main


@pytest.fixture(autouse=True)
def clear_restocking_orders():
    """Reset the in-memory restocking orders so each test starts empty."""
    main.restocking_orders.clear()
    yield
    main.restocking_orders.clear()


def forecasts_by_sku(client):
    return {f["item_sku"]: f for f in client.get("/api/demand").json()}


class TestRestockingEndpoints:
    """Test suite for restocking-related endpoints."""

    def test_demand_forecast_pricing_fields(self, client):
        """Test that every forecast carries a unit cost and lead time."""
        response = client.get("/api/demand")
        assert response.status_code == 200

        for forecast in response.json():
            assert isinstance(forecast["unit_cost"], (int, float))
            assert forecast["unit_cost"] > 0
            assert isinstance(forecast["lead_time_days"], int)
            assert forecast["lead_time_days"] > 0

    def test_get_restocking_orders_empty(self, client):
        """Test that no restocking orders exist before any are placed."""
        response = client.get("/api/restocking-orders")
        assert response.status_code == 200
        assert response.json() == []

    def test_create_restocking_order(self, client):
        """Test placing an order: server pricing, max lead time and delivery date."""
        forecasts = forecasts_by_sku(client)
        payload = {
            "budget": 100000,
            "items": [
                {"item_sku": "GSK-203", "quantity": 100},
                {"item_sku": "MTR-304", "quantity": 2},
            ],
        }
        response = client.post("/api/restocking-orders", json=payload)
        assert response.status_code == 201

        order = response.json()
        assert order["order_number"] == "RST-0001"
        assert order["status"] == "Submitted"
        assert order["budget"] == 100000
        assert len(order["items"]) == 2

        expected_total = sum(
            line["quantity"] * forecasts[line["item_sku"]]["unit_cost"]
            for line in payload["items"]
        )
        assert abs(order["total_cost"] - expected_total) < 0.01
        for item in order["items"]:
            forecast = forecasts[item["item_sku"]]
            assert item["item_name"] == forecast["item_name"]
            assert item["unit_cost"] == forecast["unit_cost"]
            assert abs(item["line_total"] - item["quantity"] * item["unit_cost"]) < 0.01

        expected_lead = max(forecasts["GSK-203"]["lead_time_days"], forecasts["MTR-304"]["lead_time_days"])
        assert order["lead_time_days"] == expected_lead

        submitted = datetime.fromisoformat(order["submitted_date"])
        delivery = datetime.fromisoformat(order["expected_delivery"])
        assert delivery - submitted == timedelta(days=expected_lead)

    def test_create_restocking_order_ignores_client_prices(self, client):
        """Test that extra client-supplied price fields cannot change the total."""
        forecasts = forecasts_by_sku(client)
        payload = {
            "budget": 100000,
            "items": [{"item_sku": "WDG-001", "quantity": 10, "unit_cost": 0.01}],
        }
        response = client.post("/api/restocking-orders", json=payload)
        assert response.status_code == 201
        assert abs(response.json()["total_cost"] - 10 * forecasts["WDG-001"]["unit_cost"]) < 0.01

    def test_create_restocking_order_over_budget(self, client):
        """Test that an order costing more than the budget is rejected."""
        payload = {"budget": 100, "items": [{"item_sku": "MTR-304", "quantity": 1}]}
        response = client.post("/api/restocking-orders", json=payload)
        assert response.status_code == 400
        assert "budget" in response.json()["detail"].lower()
        assert client.get("/api/restocking-orders").json() == []

    def test_create_restocking_order_unknown_sku(self, client):
        """Test that an unknown SKU is rejected."""
        payload = {"budget": 1000, "items": [{"item_sku": "NOPE-999", "quantity": 1}]}
        response = client.post("/api/restocking-orders", json=payload)
        assert response.status_code == 400
        assert "NOPE-999" in response.json()["detail"]

    @pytest.mark.parametrize("payload", [
        {"budget": 1000, "items": []},
        {"budget": 1000, "items": [{"item_sku": "GSK-203", "quantity": 0}]},
        {"budget": 1000, "items": [{"item_sku": "GSK-203", "quantity": -5}]},
        {"budget": 0, "items": [{"item_sku": "GSK-203", "quantity": 1}]},
    ])
    def test_create_restocking_order_invalid_payload(self, client, payload):
        """Test that invalid payloads fail validation."""
        response = client.post("/api/restocking-orders", json=payload)
        assert response.status_code == 422

    def test_get_restocking_orders_newest_first(self, client):
        """Test that submitted orders are listed newest first."""
        for sku in ("GSK-203", "FLT-405"):
            response = client.post(
                "/api/restocking-orders",
                json={"budget": 1000, "items": [{"item_sku": sku, "quantity": 1}]},
            )
            assert response.status_code == 201

        orders = client.get("/api/restocking-orders").json()
        assert [o["order_number"] for o in orders] == ["RST-0002", "RST-0001"]
        assert orders[0]["items"][0]["item_sku"] == "FLT-405"
