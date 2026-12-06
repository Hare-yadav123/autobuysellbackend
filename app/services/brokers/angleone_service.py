import requests

from app.services.broker.base_broker import BaseBroker


class AngelOneBroker(BaseBroker):

    BASE_URL = "https://apiconnect.angelone.in"

    def __init__(self, access_token: str):
        self.access_token = access_token

    @property
    def headers(self):

        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
        }

    def place_order(self, order):

        payload = {
            "tradingsymbol": order.symbol,
            "symboltoken": order.symbol_token,
            "transactiontype": order.transaction_type,
            "exchange": order.exchange,
            "ordertype": order.order_type,
            "producttype": order.product_type,
            "duration": "DAY",
            "price": order.price,
            "quantity": order.quantity,
        }

        response = requests.post(
            f"{self.BASE_URL}/rest/secure/angelbroking/order/v1/placeOrder",
            json=payload,
            headers=self.headers,
            timeout=10,
        )

        response.raise_for_status()

        return response.json()