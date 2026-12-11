from langchain.tools import tool

from order_tools import match_reported_order


def build_order_lookup_tool(conn):
    @tool
    def lookup_reported_order(
        supplier_id: str,
        product_id: str,
        reported_qty: int | None = None,
    ) -> dict:
        """Find open purchase orders matching a supplier's report for a product.

        Omit reported_qty when the report gives no quantity to include all matching
        orders. Supply it to require an exact match on the full order quantity.
        """
        return match_reported_order(conn, supplier_id, product_id, reported_qty).model_dump()

    return lookup_reported_order
