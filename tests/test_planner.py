import sys
import unittest
from pathlib import Path


BACKEND_DIR = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from models import Traveler, TripConstraints  # noqa: E402
from planner import plan_trip  # noqa: E402


class IntercityTransportAllocationTests(unittest.TestCase):
    def make_plan(self, days, start_location):
        constraints = TripConstraints(
            travelers=[Traveler(type="adult")],
            budget=10000,
            days=days,
            destination="杭州",
            start_location=start_location,
            start_date="2026-03-10",
            need_rental_car=False,
        )
        return plan_trip(constraints)

    def assert_daily_totals_match_summary(self, plan):
        daily_total = round(sum(day.daily_total for day in plan.days), 2)
        self.assertEqual(daily_total, plan.summary["total_cost"])

    def test_one_day_plan_allocates_full_round_trip_cost(self):
        plan = self.make_plan(days=1, start_location="北京")

        self.assertGreater(plan.summary["transport_total"], 0)
        self.assertEqual(
            plan.days[0].transport_cost,
            plan.summary["transport_total"],
        )
        self.assertTrue(plan.days[0].transport_info["description"].startswith("往返:"))
        self.assert_daily_totals_match_summary(plan)

    def test_multi_day_plan_keeps_outbound_and_return_split(self):
        plan = self.make_plan(days=2, start_location="北京")

        allocated_transport = sum(day.transport_cost for day in plan.days)
        self.assertEqual(allocated_transport, plan.summary["transport_total"])
        self.assertTrue(plan.days[0].transport_info["description"].startswith("去程:"))
        self.assertTrue(plan.days[-1].transport_info["description"].startswith("返程:"))
        self.assert_daily_totals_match_summary(plan)

    def test_one_day_plan_without_intercity_transport_has_no_transport_cost(self):
        plan = self.make_plan(days=1, start_location="")

        self.assertEqual(plan.summary["transport_total"], 0)
        self.assertEqual(plan.days[0].transport_cost, 0)
        self.assertIsNone(plan.days[0].transport_info)
        self.assert_daily_totals_match_summary(plan)


if __name__ == "__main__":
    unittest.main()
