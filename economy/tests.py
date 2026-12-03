from datetime import datetime, timedelta
from decimal import Decimal
from unittest.mock import patch

from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from economy.models import Item, PriceHistory


# Create your tests here.
class ItemAPITests(APITestCase):
    def setUp(self) -> None:
        self.item = Item.objects.create(id="123456789")

        self.list_url = reverse("item-list")
        self.detail_url = reverse("item-detail", kwargs={"pk": self.item.pk})

    def test_create_item(self):
        payload = {"id": "219866"}

        response = self.client.post(self.list_url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.json()["id"], payload["id"])
        self.assertEqual(Item.objects.count(), 2)
        self.assertTrue(Item.objects.filter(id=payload["id"]).exists())

    def test_retrieve_single_item(self):
        response = self.client.get(self.detail_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()["id"], self.item.id)

    def test_list_items(self):
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.json()), 1)
        self.assertEqual(response.json()[0]["id"], self.item.id)

    def test_delete_item(self):
        response = self.client.delete(self.detail_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(Item.objects.count(), 0)

    def test_update_item_not_allowed(self):
        payload = {"name": "Updated Name"}

        response = self.client.patch(self.detail_url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)


class ItemPriceHistoryAPITests(APITestCase):
    def setUp(self) -> None:
        self.item_with_prices = Item.objects.create(id="1234", name="Epic Item")
        self.item_without_prices = Item.objects.create(id="2222")
        self.dummy_item = Item.objects.create(id="785", name="Trash Item")

        now = timezone.now()
        self.price_new = self._create_price(
            self.item_with_prices, "Thrall", Decimal(122.79), now
        )
        self.price_old = self._create_price(
            self.item_with_prices,
            "Silvermoon",
            Decimal(8562.45),
            now - timedelta(days=2),
        )
        self._create_price(
            self.dummy_item, "Moonguard", Decimal(9999999.99), now
        )  # Dummy instance that should not leak

    def test_retrieve_item_with_prices(self):
        response = self.client.get(self._get_url(self.item_with_prices.id))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()["id"], self.item_with_prices.id)
        self.assertEqual(response.json()["name"], self.item_with_prices.name)

        prices = response.json()["prices"]
        self.assertEqual(len(prices), 2)
        self.assertEqual(prices[0]["id"], self.price_old.pk)
        self.assertEqual(prices[1]["id"], self.price_new.pk)

    def test_retrieve_item_without_prices(self):
        response = self.client.get(self._get_url(self.item_without_prices.id))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()["id"], self.item_without_prices.id)
        self.assertEqual(response.json()["prices"], [])

    def test_retrieve_nonexistent_item(self):
        response = self.client.get(self._get_url("3333-33"))

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def _create_price(
        self, item: Item, server: str, price: Decimal, timestamp: datetime
    ) -> PriceHistory:
        """Creates a `PriceHistory` instance with a custom timestamp."""
        with patch("django.utils.timezone.now", return_value=timestamp):
            return PriceHistory.objects.create(
                item=item,
                server=server,
                price=price,
            )

    def _get_url(self, pk: str) -> str:
        return reverse("item-prices", kwargs={"pk": pk})
