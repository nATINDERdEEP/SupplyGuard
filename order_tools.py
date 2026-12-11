import sqlite3

from schemas import OrderMatch

def find_open_orders(
        conn: sqlite3.Connection,
        supplier_id: str,
        product_id: str
) -> list[dict]:
    """
    Find open orders for a given supplier and product.

    Args:
        conn (sqlite3.Connection): The database connection.
        supplier_id (str): The ID of the supplier.
        product_id (str): The ID of the product.

    Returns:
        list[dict]: A list of dictionaries representing open orders.
    """
    cursor = conn.cursor()
    query = """
        SELECT order_id, supplier_id, product_id, ordered_qty
        FROM purchase_orders
        WHERE supplier_id = ? AND product_id = ? AND status = 'open'
        ORDER BY order_id
    """
    cursor.execute(query, (supplier_id, product_id))
    rows = cursor.fetchall()

    # Convert rows to a list of dictionaries
    open_orders = [
        {"order_id": row[0], "supplier_id": row[1], "product_id": row[2], "ordered_qty": row[3]}
        for row in rows
    ]

    return open_orders


def match_reported_order(
    conn: sqlite3.Connection,
    supplier_id: str,
    product_id: str,
    reported_qty: int | None = None,
) -> OrderMatch:
    """
    Match a reported order against open orders in the database.

    Args:
        conn (sqlite3.Connection): The database connection.
        supplier_id (str): The ID of the supplier.
        product_id (str): The ID of the product.
        reported_qty (int | None): If given, must match the full order quantity.
            This lookup assumes orders ship in full.

    Returns:
        OrderMatch: An instance of OrderMatch containing the match results.
    """

    open_orders = find_open_orders(conn, supplier_id, product_id)
    candidates = open_orders
    if reported_qty is not None:
        candidates = [order for order in open_orders if order["ordered_qty"] == reported_qty]
    candidate_order_ids = [order["order_id"] for order in candidates]

    order_label = "order" if len(open_orders) == 1 else "orders"
    reason = f"Found {len(open_orders)} open {order_label} for supplier {supplier_id} and product {product_id}."
    if reported_qty is not None:
        reason += f" {len(candidates)} matched the reported quantity of {reported_qty} units."

    if not candidate_order_ids:
        match_status = "no_match"
    elif len(candidate_order_ids) == 1:
        match_status = "matched"
    else:
        match_status = "ambiguous"

    return OrderMatch(
        supplier_id=supplier_id,
        candidate_order_ids=candidate_order_ids,
        reason=reason,
        match_status=match_status
    )
