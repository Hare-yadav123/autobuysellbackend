from abc import ABC, abstractmethod


class BaseBroker(ABC):

    @abstractmethod
    def place_order(self, order):
        pass

    @abstractmethod
    def modify_order(self, order_id, order):
        pass

    @abstractmethod
    def cancel_order(self, order_id):
        pass