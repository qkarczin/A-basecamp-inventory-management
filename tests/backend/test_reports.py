"""
Tests for report API endpoints (/api/reports/quarterly, /api/reports/monthly-trends).
"""
import pytest

import main


def _extra_order(order_date, total_value=100.0, status="Delivered"):
    """Minimal order dict, used to inject orders outside the 2025 mock data."""
    return {
        "id": f"test-{order_date}",
        "order_number": f"TEST-{order_date}",
        "customer": "Test Customer",
        "items": [],
        "status": status,
        "warehouse": "Tokyo",
        "category": "Sensors",
        "order_date": order_date,
        "expected_delivery": order_date,
        "total_value": total_value,
    }


@pytest.fixture
def extra_orders(monkeypatch):
    """Replace main.orders with the mock data plus the given orders, for this test only."""
    def _apply(*orders):
        monkeypatch.setattr(main, "orders", main.orders + list(orders))
    return _apply


def _decimals(value):
    text = repr(value)
    return len(text.split(".")[1]) if "." in text else 0


class TestReportsEndpoints:
    """Test suite for report endpoints."""

    def test_get_quarterly_reports(self, client):
        """Quarterly report returns the four 2025 quarters with the full structure."""
        response = client.get("/api/reports/quarterly")
        assert response.status_code == 200

        data = response.json()
        assert [q["quarter"] for q in data] == ["Q1-2025", "Q2-2025", "Q3-2025", "Q4-2025"]
        for q in data:
            for field in ("total_orders", "total_revenue", "delivered_orders",
                          "avg_order_value", "fulfillment_rate"):
                assert field in q
            assert isinstance(q["total_orders"], int)
            assert 0 <= q["fulfillment_rate"] <= 100

    def test_get_monthly_trends(self, client):
        """Monthly trends return 12 months of 2025 in chronological order."""
        response = client.get("/api/reports/monthly-trends")
        assert response.status_code == 200

        data = response.json()
        months = [m["month"] for m in data]
        assert months == sorted(months)
        assert len(months) == 12
        for m in data:
            assert isinstance(m["order_count"], int)
            assert isinstance(m["revenue"], (int, float))

    def test_report_money_is_rounded_to_cents(self, client):
        """Revenue values carry at most 2 decimals (no float artifacts like .9399999995)."""
        quarterly = client.get("/api/reports/quarterly").json()
        monthly = client.get("/api/reports/monthly-trends").json()

        for q in quarterly:
            assert _decimals(q["total_revenue"]) <= 2
            assert _decimals(q["avg_order_value"]) <= 2
        for m in monthly:
            assert _decimals(m["revenue"]) <= 2

    def test_reports_totals_match_orders(self, client):
        """Quarterly and monthly totals both match the raw orders endpoint."""
        all_orders = client.get("/api/orders").json()
        expected_revenue = sum(o["total_value"] for o in all_orders)

        quarterly = client.get("/api/reports/quarterly").json()
        monthly = client.get("/api/reports/monthly-trends").json()

        assert sum(q["total_orders"] for q in quarterly) == len(all_orders)
        assert sum(m["order_count"] for m in monthly) == len(all_orders)
        assert abs(sum(q["total_revenue"] for q in quarterly) - expected_revenue) < 0.05
        assert abs(sum(m["revenue"] for m in monthly) - expected_revenue) < 0.05

    def test_quarterly_calculations(self, client):
        """Average order value and fulfillment rate are derived from the quarter's counts."""
        for q in client.get("/api/reports/quarterly").json():
            assert abs(q["avg_order_value"] - q["total_revenue"] / q["total_orders"]) < 0.01
            expected_rate = q["delivered_orders"] / q["total_orders"] * 100
            assert abs(q["fulfillment_rate"] - expected_rate) < 0.06

    @pytest.mark.parametrize("query, field, value", [
        ("warehouse=Tokyo", "warehouse", "Tokyo"),
        ("category=Sensors", "category", "sensors"),
        ("status=Delivered", "status", "delivered"),
    ])
    def test_get_reports_by_filter(self, client, query, field, value):
        """Each filter narrows both reports to exactly the orders the orders endpoint returns."""
        filtered_orders = client.get(f"/api/orders?{query}").json()
        assert all(str(o[field]).lower() == value.lower() for o in filtered_orders)

        quarterly = client.get(f"/api/reports/quarterly?{query}").json()
        monthly = client.get(f"/api/reports/monthly-trends?{query}").json()

        assert sum(q["total_orders"] for q in quarterly) == len(filtered_orders)
        assert sum(m["order_count"] for m in monthly) == len(filtered_orders)

    def test_get_reports_by_quarter_filter(self, client):
        """month=Q1-2025 keeps only Q1 in the quarterly report and Jan-Mar in the monthly one."""
        quarterly = client.get("/api/reports/quarterly?month=Q1-2025").json()
        monthly = client.get("/api/reports/monthly-trends?month=Q1-2025").json()

        assert [q["quarter"] for q in quarterly] == ["Q1-2025"]
        assert [m["month"] for m in monthly] == ["2025-01", "2025-02", "2025-03"]

    def test_get_reports_multiple_filters(self, client):
        """Combined filters still agree with the orders endpoint."""
        query = "warehouse=London&category=Sensors&month=2025-05"
        filtered_orders = client.get(f"/api/orders?{query}").json()

        monthly = client.get(f"/api/reports/monthly-trends?{query}").json()
        assert sum(m["order_count"] for m in monthly) == len(filtered_orders)
        assert all(m["month"] == "2025-05" for m in monthly)

    def test_get_reports_filter_with_no_match(self, client):
        """A filter matching nothing returns empty lists, not an error."""
        for path in ("/api/reports/quarterly", "/api/reports/monthly-trends"):
            response = client.get(f"{path}?warehouse=Nowhere")
            assert response.status_code == 200
            assert response.json() == []

    def test_quarterly_counts_orders_from_any_year(self, client, extra_orders):
        """Orders outside 2025 get their own quarter (they used to be dropped silently)."""
        extra_orders(_extra_order("2026-02-10T09:00:00", 250.0),
                     _extra_order("2024-11-03T09:00:00", 50.0))

        data = client.get("/api/reports/quarterly").json()
        quarters = [q["quarter"] for q in data]

        # Chronological across years, not alphabetical ('Q1-2026' must come after 'Q4-2025').
        assert quarters == ["Q4-2024", "Q1-2025", "Q2-2025", "Q3-2025", "Q4-2025", "Q1-2026"]
        q1_2026 = data[-1]
        assert q1_2026["total_orders"] == 1
        assert q1_2026["total_revenue"] == 250.0

        monthly = client.get("/api/reports/monthly-trends").json()
        assert sum(q["total_orders"] for q in data) == sum(m["order_count"] for m in monthly)

    def test_reports_skip_malformed_dates(self, client, extra_orders):
        """Orders with a missing or malformed date are ignored by both reports."""
        baseline = client.get("/api/reports/monthly-trends").json()
        extra_orders(_extra_order(""), _extra_order("not-a-date"), _extra_order("2025-13-01"))

        for path in ("/api/reports/quarterly", "/api/reports/monthly-trends"):
            assert client.get(path).status_code == 200

        monthly = client.get("/api/reports/monthly-trends").json()
        assert [m["month"] for m in monthly] == [m["month"] for m in baseline]
