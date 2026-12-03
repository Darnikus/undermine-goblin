from dataclasses import dataclass
from typing import Literal, TypedDict


class ItemData(TypedDict):
    """Represents the serialized item payload from an API call.

    Attributes:
        id (str): An item's ID.
        name (str): An item's name.
        display (str): An item's display text.
    """

    id: str
    name: str
    display: str


class PriceHistoryData(TypedDict):
    """Represents the serialized price-history payload from an API call.

    Attributes:
        id: An price-history's ID.
        server: A server with the lowest item price.
        price: An item's price.
        timestamp: A timestamp indicating when the price was recorded.
    """

    id: int
    server: str
    price: str
    timestamp: str


class ItemPriceHistoryData(ItemData):
    """Represents the serialized item with price-history payload from an API call.

    Attributes:
        prices: A collection of `PriceHistoryData` instances.
    """

    prices: list[PriceHistoryData]


@dataclass(frozen=True)
class OkResponse[T]:
    """Represents a successful API response with a typed payload.

    Evaluates to `True` in boolean contexts, allowing static type checkers
    to automatically narrow `ApiResponse[T]` to `OkResponse[T]`.

    Attributes:
        data (T): The parsed payload of type `T`.
        success (Literal[True]): Always `True` to indicate a successful operation.
    """

    data: T
    success: Literal[True] = True

    def __bool__(self) -> Literal[True]:
        """Returns `True` to support truthiness check (`if response:`)."""
        return True


@dataclass(frozen=True)
class FailResponse:
    """Represents a failed API response with an error message.

    Evaluates to `False` in boolean contexts, allowing static type checkers
    to automatically narrow `ApiResponse[T]` to `FailResponse`.

    Attributes:
        message (str): A clear, easy-to-understand error message that can be
            shown directly to end users.
        success (Literal[False]): Always `False` to indicate a failed operation.
    """

    message: str
    success: Literal[False] = False

    def __bool__(self) -> Literal[False]:
        """Returns `False` to support truthiness checks (`if not response:`)."""
        return False


type ApiResponse[T] = OkResponse[T] | FailResponse
"""Discriminated union representing the outcome of an API call.

Use a standard truthiness check to narrow the type before accessing safely
attributes:

Example:

    >>> response = await fetch_items()
    >>> if response:
    ...     print(response.data)    # Narrowed to OkResponse[T]
    ... else:
    ...     print(response.message) # Narrowed to FailResponse
"""
