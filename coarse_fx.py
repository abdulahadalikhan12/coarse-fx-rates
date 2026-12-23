"""How much a two-decimal exchange rate moves a revalued balance."""
import csv
import sys
from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")
UNITS_IN_CLP = Decimal(300_000_000)  # each test position is worth about this much


def round_half_up(value, step=CENT):
    return value.quantize(step, rounding=ROUND_HALF_UP)


def load(path="rates.csv"):
    with open(path, encoding="utf-8", newline="") as handle:
        return [{k: v if k == "date" else Decimal(v) for k, v in row.items()}
                for row in csv.DictReader(handle)]


def direct(row, code):
    """The pair published against the peso, at two decimals."""
    return round_half_up(row[code])


def through_usd(row, code):
    """USD/CLP and USD/<code>, each at two decimals, then divided."""
    return round_half_up(row["usd"]) / round_half_up(row["usd"] / row[code])


def monthly_results(rows, code, units, rate):
    """Exchange gain or loss of holding `units` over each month, in whole pesos."""
    values = [round_half_up(units * rate(row, code), Decimal(1)) for row in rows]
    return [later - earlier for earlier, later in zip(values, values[1:])]


def compare(rows, code, rate):
    units = round_half_up(UNITS_IN_CLP / rows[0][code], Decimal(1))
    exact = monthly_results(rows, code, units, lambda row, c: row[c])
    coarse = monthly_results(rows, code, units, rate)
    errors = [c - e for c, e in zip(coarse, exact)]
    return {
        "units": units, "exact": exact, "coarse": coarse, "errors": errors,
        "worst": max(errors, key=abs),
        "wrong_direction": sum(1 for c, e in zip(coarse, exact) if c * e < 0),
        "worst_rate_error": max(abs(rate(r, code) / r[code] - 1) for r in rows),
    }


def main():
    rows = load(sys.argv[1] if len(sys.argv) > 1 else "rates.csv")
    print(f"{len(rows)} month ends, {rows[0]['date']} to {rows[-1]['date']}, "
          f"positions of about CLP {UNITS_IN_CLP:,}\n")
    print("currency  rate used      worst rate error  worst monthly error (CLP)  wrong direction")
    for code in ("cop", "ars", "mxn", "brl", "pen"):
        for name, rate in (("direct, 2 dp", direct), ("through USD", through_usd)):
            r = compare(rows, code, rate)
            print(f"{code.upper():<10}{name:<15}{r['worst_rate_error']:>15.3%}"
                  f"{r['worst']:>+26,}{r['wrong_direction']:>12} of {len(r['errors'])}")
    r = compare(rows, "cop", direct)
    print(f"\nCOP {r['units']:,}, month by month (CLP)")
    print("month end    full rate  2 dp      gain/loss, full    gain/loss, 2 dp")
    for row, e, c in zip(rows[1:], r["exact"], r["coarse"]):
        flag = "  <- opposite sign" if c * e < 0 else "  <- shows nothing" if c == 0 else ""
        print(f"{row['date']}   {row['cop']:.5f}   {direct(row, 'cop')}{e:>18,}{c:>19,}{flag}")


if __name__ == "__main__":
    main()
