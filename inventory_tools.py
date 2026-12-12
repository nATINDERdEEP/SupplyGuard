

def simulate_inventory(
    opening_stock: int,
    daily_demand: list[int],
    arrivals_by_day: dict[int, int],
) -> list[dict[str, int]]:
    """
    Simulate inventory levels over a series of days.

    Args:
        opening_stock (int): The initial stock level at the start of the simulation.
        daily_demand (list[int]): A list of daily demand values for each day.
        arrivals_by_day (dict[int, int]): A dictionary mapping day numbers to arrival quantities.

    Returns:
        list[dict[str, int]]: A list of dictionaries representing the inventory state for each day.
    """
    if opening_stock < 0 or any(q < 0 for q in daily_demand):
        raise ValueError("Opening stock and forecast demand must be nonnegative")
    if any(day < 1 or qty < 0 for day, qty in arrivals_by_day.items()):
        raise ValueError("Arrivals require a positive day and nonnegative quantity")
    inventory_state = []
    current_stock = opening_stock

    for day, demand in enumerate(daily_demand, start=1):
        # Check for arrivals on the current day
        arrivals = arrivals_by_day.get(day, 0)
        available_stock = current_stock + arrivals

        # Calculate stock after meeting demand
        fulfilled = min(available_stock, demand)
        stock_after_demand = available_stock - fulfilled

        # Record the day's inventory state
        inventory_state.append({
            "day": day,
            "opening_stock": current_stock,
            "arrivals": arrivals,
            "demand": demand,
            "fulfilled": fulfilled,
            "unmet": demand - fulfilled,
            "closing_stock": stock_after_demand
        })

        # Update current stock for the next day
        current_stock = stock_after_demand

    return inventory_state

def assess_delay_impact(
    opening_stock: int,
    daily_demand: list[int],
    shipment_qty: int,
    original_day: int,
    revised_day: int,
    loss_per_unmet_unit_inr: int,
    other_arrivals: dict[int, int] | None = None,
) -> dict[str, int]:
    """
    Assess the financial impact of a delayed shipment on inventory levels.

    Args:
        opening_stock (int): The initial stock level at the start of the simulation.
        daily_demand (list[int]): A list of daily demand values for each day.
        shipment_qty (int): The quantity of the delayed shipment.
        original_day (int): The day the shipment was originally scheduled to arrive.
        revised_day (int): The day the shipment is now expected to arrive.
        loss_per_unmet_unit_inr (int): The financial loss incurred per unit of unmet demand.

    Returns:
        dict[str, int]: Baseline and delayed unmet units, plus the additional
            unmet units and loss in INR attributable to the delay.
    """
    if revised_day < original_day or shipment_qty < 0 or loss_per_unmet_unit_inr < 0:
        raise ValueError("Invalid delay dates, shipment quantity, or unit loss")
    # Simulate inventory with the original shipment day
    arrivals_original = dict(other_arrivals or {})
    arrivals_original[original_day] = arrivals_original.get(original_day, 0) + shipment_qty
    inventory_original = simulate_inventory(opening_stock, daily_demand, arrivals_original)

    # Simulate inventory with the revised shipment day
    arrivals_revised = dict(other_arrivals or {})
    arrivals_revised[revised_day] = arrivals_revised.get(revised_day, 0) + shipment_qty
    inventory_revised = simulate_inventory(opening_stock, daily_demand, arrivals_revised)

    baseline_unmet_units = sum(day["unmet"] for day in inventory_original)
    delayed_unmet_units = sum(day["unmet"] for day in inventory_revised)
    additional_unmet_units = delayed_unmet_units - baseline_unmet_units

    return {
        "baseline_unmet_units": baseline_unmet_units,
        "delayed_unmet_units": delayed_unmet_units,
        "additional_unmet_units": additional_unmet_units,
        "additional_loss_inr": additional_unmet_units * loss_per_unmet_unit_inr,
    }
