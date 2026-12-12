import sqlite3
import unittest
from tempfile import TemporaryDirectory
from unittest.mock import patch
from enterprise import alternatives, facts, impact, seed
from inventory_tools import assess_delay_impact, simulate_inventory
from roles import check_lookup_evidence, delay_conflict
from supplyguard import DEMO, resume, session, snapshot, start


class ProcurementTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        seed(self.db)
        self.record = facts(self.db,"PO-101")

    def test_daily_balance(self):
        rows = simulate_inventory(3,[2,3,2],{2:2})
        prior = 3
        for row in rows:
            self.assertEqual(prior,row["opening_stock"])
            self.assertEqual(prior+row["arrivals"],row["fulfilled"]+row["closing_stock"])
            self.assertEqual(row["demand"],row["unmet"]+row["fulfilled"])
            prior = row["closing_stock"]

    def test_fixed_horizon(self):
        self.assertEqual(assess_delay_impact(2,[2,2,2],3,2,4,500)["additional_loss_inr"],1500)

    def test_zero_demand(self):
        self.assertEqual(simulate_inventory(2,[0],{})[0]["unmet"],0)

    def test_invalid_forecast_and_arrival(self):
        for demand, arrivals in [([-1],{}),([1],{0:10}),([1],{2:-1})]:
            with self.subTest(demand=demand,arrivals=arrivals), self.assertRaises(ValueError):
                simulate_inventory(1,demand,arrivals)

    def test_colliding_receipts(self):
        self.assertEqual(assess_delay_impact(0,[3],2,1,2,10,{1:1})["additional_unmet_units"],2)

    def test_other_open_po_included(self):
        second = facts(self.db,"PO-102")
        self.assertEqual(second["other_confirmed_arrivals"],{12:2000})
        self.assertEqual(impact(second)["additional_loss_inr"],0)
        self.assertEqual(alternatives(self.db,second)[-1]["arrivals"][12],2000)

    def test_fixture_costs(self):
        report = impact(self.record)
        self.assertEqual((report["stockout_days"],report["first_safety_breach"],report["additional_loss_inr"]),
                         (3,7,225000))
        rows = alternatives(self.db,self.record)
        self.assertEqual((rows[0]["option_id"],rows[0]["total_cost_inr"]),("buy-ALT-A-500",34500))
        self.assertFalse(any("ALT-B" in o["option_id"] for o in rows))

    def test_conflicting_claim(self):
        self.assertTrue(delay_conflict("A two-day delay",self.record))
        self.assertFalse(delay_conflict("Delayed by seven days",self.record))

    def test_quantity_evidence(self):
        for quantity in (None,7):
            with self.assertRaises(ValueError):
                check_lookup_evidence([{"function":{"name":"lookup_reported_order","arguments":
                    {"supplier_id":"S004","product_id":"BEARING","reported_qty":quantity}}}],DEMO)


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = temp.name

    def test_durable_approval(self):
        with session(self.path) as (graph,db):
            rid = start(graph,DEMO,"rules")
            self.assertEqual(snapshot(graph,rid)["pending"][0]["kind"],"review")
            self.assertEqual(db.execute("SELECT COUNT(*) FROM simulations").fetchone()[0],0)
        with session(self.path) as (graph,db):
            self.assertEqual(resume(graph,rid,{"action":"approve"})["state"]["status"],"simulated")
            with self.assertRaises(ValueError):
                resume(graph,rid,{"action":"approve"})
            self.assertEqual(db.execute("SELECT COUNT(*) FROM simulations").fetchone()[0],1)

    def test_override_after_invalid_choice(self):
        with session(self.path) as (graph,db):
            rid = start(graph,DEMO,"rules")
            with self.assertRaises(ValueError):
                resume(graph,rid,{"action":"override","option_id":"made-up"})
            self.assertEqual(db.execute("SELECT COUNT(*) FROM simulations").fetchone()[0],0)
            result = resume(graph,rid,{"action":"override","option_id":"wait"})
            self.assertEqual(result["state"]["selected"],"wait")

    def test_reconsider_reject(self):
        with session(self.path) as (graph,db):
            rid = start(graph,DEMO,"rules")
            result = resume(graph,rid,{"action":"reconsider"})
            self.assertEqual(result["state"]["plan"]["option_id"],"expedite")
            self.assertEqual(resume(graph,rid,{"action":"reject"})["state"]["status"],"rejected")
            self.assertEqual(db.execute("SELECT COUNT(*) FROM simulations").fetchone()[0],0)

    def test_ambiguous_reply_must_be_evidenced(self):
        with session(self.path) as (graph,_):
            rid = start(graph,"S004 7-day delay for BEARING","rules")
            with self.assertRaises(ValueError):
                resume(graph,rid,{"answer":"PO-999"})
            self.assertEqual(resume(graph,rid,{"answer":"PO-101"})["pending"][0]["kind"],"review")

    def test_missing_field_budget(self):
        with session(self.path) as (graph,_):
            rid = start(graph,"A shipment is late","rules")
            resume(graph,rid,{"answer":"Unknown"})
            result = resume(graph,rid,{"answer":"Still unknown"})
            self.assertEqual(result["state"]["status"],"escalated")

    def test_tool_failure(self):
        with session(self.path) as (graph,db):
            db.execute("DROP TABLE inventory")
            rid = start(graph,DEMO,"rules")
            self.assertEqual(snapshot(graph,rid)["state"]["status"],"escalated")

    def test_invalid_model_response_is_bounded(self):
        with session(self.path) as (graph,_), patch("roles.choose_tool",return_value=([],{})) as fake:
            rid = start(graph,DEMO,"multi")
            self.assertEqual(fake.call_count,2)
            self.assertEqual(snapshot(graph,rid)["state"]["status"],"escalated")


if __name__ == "__main__":
    unittest.main()
