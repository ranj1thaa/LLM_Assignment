
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("order-management")

ORDERS = {
    "ORD-101": {
        "customer": "John",
        "item": "Laptop",
        "status": "Delivered"
    },
    "ORD-102": {
        "customer": "Alice",
        "item": "Mobile Phone",
        "status": "Out for delivery"
    },
    "ORD-103": {
        "customer": "David",
        "item": "Headphones",
        "status": "Processing"
    },
    "ORD-104": {
        "customer": "Sarah",
        "item": "Keyboard",
        "status": "Shipped"
    }
}


@mcp.tool()
def get_order_status(order_id: str) -> str:
    """
    Get the delivery status and details of an order.
    Use this when a user asks about a specific order ID.
    """

    order_id = order_id.upper().strip()

    order = ORDERS.get(order_id)

    if not order:
        return f"Order {order_id} not found."

    return (
        f"Order ID: {order_id}\n"
        f"Customer: {order['customer']}\n"
        f"Item: {order['item']}\n"
        f"Status: {order['status']}"
    )


@mcp.tool()
def list_orders(status: str = "") -> str:
    """
    List all orders or filter orders by delivery status.
    Use this when a user asks to see orders.
    The status parameter is optional.
    """

    matching_orders = []

    for order_id, order in ORDERS.items():

        if status and status.lower() not in order["status"].lower():
            continue

        matching_orders.append(
            f"{order_id}: {order['item']} - {order['status']}"
        )

    if not matching_orders:
        return "No matching orders found."

    return "\n".join(matching_orders)


if __name__ == "__main__":
    mcp.run(transport="stdio")
