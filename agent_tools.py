from typing import Literal

from langchain.tools import tool

from order_tools import match_reported_order


@tool
def request_report_details(missing_field: Literal["supplier_id", "product_id", "both"]) -> str:
    """Ask for a required identifier absent from the disruption report. Quantity is optional."""
    fields = {"supplier_id": "supplier ID", "product_id": "product ID", "both": "supplier and product IDs"}
    return f"Please supply the {fields[missing_field]} from the delay notice."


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
