from abc import ABC, abstractmethod
from decimal import Decimal

class BaseCart(ABC):
    """Общий интерфейс корзины пользователя."""

    @abstractmethod
    def add(self, product, quantity=1, override_quantity=False):
        ...

    @abstractmethod
    def remove(self, product):
        ...

    @abstractmethod
    def clear(self):
        ...

    @abstractmethod
    def __iter__(self):
        ...

    def __len__(self):
        return sum(item['quantity'] for item in self)

    def get_total_price(self):
        return sum(Decimal(item['price']) * item['quantity'] for item in self)