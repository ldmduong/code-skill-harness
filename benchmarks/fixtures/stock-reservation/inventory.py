"""Reserve inventory for an order."""


def reserve(stock: dict[str, int], lines: list[tuple[str, int]]) -> bool:
    """Return whether the order could be reserved."""
    for sku, quantity in lines:
        if stock.get(sku, 0) < quantity:
            return False
        stock[sku] -= quantity
    return True
