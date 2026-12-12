"""Validated communication between roles and the human review boundary."""
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Investigation(Contract):
    order_id: str
    supplier_id: str
    source: str = "purchase_orders"


class ImpactReport(Contract):
    order_id: str
    baseline_unmet_units: int = Field(ge=0)
    delayed_unmet_units: int = Field(ge=0)
    additional_unmet_units: int
    additional_loss_inr: int
    revised_day: int
    first_safety_breach: int | None
    stockout_days: int
    coverage_days: float | None


class Recommendation(Contract):
    order_id: str
    option_id: str
    residual_unmet_units: int
    incremental_cost_inr: int
    total_cost_inr: int
    net_benefit_inr: int


class Review(Contract):
    action: Literal["approve", "override", "reject", "reconsider"]
    option_id: str | None = None


class Clarification(Contract):
    answer: str = Field(min_length=1, max_length=2000)
