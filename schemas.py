# typed handoff between the Risk Intelligence and Impact Analysis agent

from typing import Literal, Self
from pydantic import BaseModel, model_validator

class OrderMatch(BaseModel):
    supplier_id: str 
    candidate_order_ids: list[str]
    reason: str
    match_status: Literal["matched", "ambiguous", "no_match"]

    @model_validator(mode="after")
    def check_candidates(self) -> Self:
        ids = self.candidate_order_ids
        count = len(ids)

        if len(set(ids)) != count:
            raise ValueError("Duplicate candidate_order_ids found.")

        if count == 0:
            expected_status = "no_match"
        elif count == 1:
            expected_status = "matched"
        else:
            expected_status = "ambiguous"

        if self.match_status != expected_status:
            raise ValueError(
                f"match_status '{self.match_status}' does not match the number of candidate_order_ids ({count}). "
                f"Expected '{expected_status}'."
            )   

        return self


if __name__ == "__main__":
    message = OrderMatch(
        supplier_id="S004",
        candidate_order_ids=["PO-101", "PO-102"],
        reason="Both open orders match supplier S004 and the reported product.",
        match_status="ambiguous"
    )
    print(message.model_dump())