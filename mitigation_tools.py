
from inventory_tools import simulate_inventory


def score_option(
    opening_stock: int,
    daily_demand: list[int],
    arrivals_by_day: dict[int, int],
    incremental_cost_inr: int,
    loss_per_unmet_unit_inr: int,
) -> dict[str, int]:
    """
    Score a mitigation option based on its impact on inventory levels and associated costs.

    Args:
        opening_stock (int): The initial stock level at the start of the simulation.
        daily_demand (list[int]): A list of daily demand values for each day.
        arrivals_by_day (dict[int, int]): A dictionary mapping days to shipment quantities.
        incremental_cost_inr (int): The additional cost incurred for this mitigation option.
        loss_per_unmet_unit_inr (int): The financial loss incurred per unit of unmet demand.

    Returns:
        dict[str, int]: Unmet units across all days, shortage loss in INR,
            the option's incremental cost in INR, and their combined cost in INR.
    """
    if incremental_cost_inr < 0 or loss_per_unmet_unit_inr < 0:
        raise ValueError("Option costs must be nonnegative")
    # Simulate inventory with the given arrivals
    inventory_state = simulate_inventory(opening_stock, daily_demand, arrivals_by_day)

    unmet_units = sum(day["unmet"] for day in inventory_state)
    shortage_loss_inr = unmet_units * loss_per_unmet_unit_inr

    return {
        "unmet_units": unmet_units,
        "shortage_loss_inr": shortage_loss_inr,
        "incremental_cost_inr": incremental_cost_inr,
        "total_cost_inr": shortage_loss_inr + incremental_cost_inr,
    }
