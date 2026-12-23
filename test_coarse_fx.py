import unittest
from decimal import Decimal as D

import coarse_fx as fx


class CoarseFx(unittest.TestCase):
    def test_rounds_half_up(self):
        self.assertEqual(fx.round_half_up(D("0.235")), D("0.24"))
        self.assertEqual(fx.round_half_up(D("0.2349")), D("0.23"))

    def test_small_move_across_the_rounding_step_becomes_a_four_percent_move(self):
        rows = [{"cop": D("0.2349")}, {"cop": D("0.2351")}]
        exact = fx.monthly_results(rows, "cop", D(1_000_000), lambda r, c: r[c])
        coarse = fx.monthly_results(rows, "cop", D(1_000_000), fx.direct)
        self.assertEqual((exact, coarse), ([D(200)], [D(10_000)]))

    def test_monthly_errors_add_up_to_the_error_at_the_two_ends(self):
        rows = fx.load()
        r = fx.compare(rows, "cop", fx.direct)
        ends = [fx.round_half_up(r["units"] * f(row, "cop"), D(1))
                for f in (fx.direct, lambda row, c: row[c]) for row in (rows[0], rows[-1])]
        self.assertEqual(sum(r["errors"]), (ends[1] - ends[0]) - (ends[3] - ends[2]))

    def test_going_through_usd_helps_cop_and_hurts_pen(self):
        rows = fx.load()
        worst = lambda code, rate: abs(fx.compare(rows, code, rate)["worst"])
        self.assertLess(worst("cop", fx.through_usd), worst("cop", fx.direct) / 100)
        self.assertGreater(worst("pen", fx.through_usd), worst("pen", fx.direct))


if __name__ == "__main__":
    unittest.main()
