# coarse-fx-rates

What a two-decimal exchange rate does to month-end revaluation when the currency is worth less than one peso.

I wrote this after reading the [Sintropix FX docs](https://github.com/sintropix/docs/blob/main/api-reference/fx-rates.mdx). They say the Banco Central de Chile publishes at most two decimals, that a Colombian peso rate looks like `"0.24"`, and that the rounding carries through to the converted amount. This measures how far it carries.

Independent work, not affiliated with Sintropix. I have not used the product. Written with AI assistance.

## Result

A Chilean company holds COP 1,248,426,203 (about CLP 300 million) from December 2025 to November 2026 and revalues it each month end.

- At two decimals, the monthly exchange gain or loss is wrong by up to **CLP 6.2 million**, about 2% of the balance.
- In 3 of 11 months it shows no gain or loss at all. The largest real change it hides is a CLP 5.7 million loss, in April.
- Dividing `USD/CLP` by `USD/COP`, each at two decimals, cuts the worst error to CLP 2,182.

Worst monthly error in CLP, for positions of about CLP 300 million:

| Currency | Direct rate, 2 decimals | Through USD |
|---|---|---|
| COP | 6,190,783 | 2,182 |
| ARS | 2,391,376 | 3,206 |
| MXN | 40,240 | 148,292 |
| BRL | 12,763 | 449,730 |
| PEN | 9,468 | 606,343 |

So going through USD helps only the currencies worth less than one Chilean peso. For the others the direct rate is better.

## Run it

Python 3.10+, no packages.

```
python coarse_fx.py            # the numbers above
python -m unittest             # 4 tests
```

## Limits

- `rates.csv` holds market rates from the open [currency-api](https://github.com/fawazahmed0/exchange-api) dataset, rounded here to two decimals. They are not the central bank's own figures, so exact amounts will differ.
- One year, one position size, month ends only.
- Whether a Chilean company may use a rate derived through USD in its statutory books is a question for an accountant. For management or consolidated reports it may be simpler.
- Each month's result is measured as the change in the balance's value. The errors do not compound: over any period they add up to the rounding error at its two ends. Here that is CLP 6.3 million for the year, because November's 0.29525 rounds up to 0.30.
