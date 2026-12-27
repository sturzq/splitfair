# splitfair

Work out who owes whom after a trip, a dinner or a shared flat.
Pure Python, no dependencies.

## Usage

Requires Python 3.8 or newer.

```bash
python3 splitfair.py examples/trip.csv
```

```
Ioana pays Ana 66.50
Radu pays Ana 66.00
Mihai pays Ana 11.00
```

## Input format

A CSV file with one expense per row. Separate participants with `;`, and
include the payer if they share the cost. All amounts use one currency.

```csv
payer,amount,participants
Ana,240.00,Ana;Mihai;Ioana;Radu
Mihai,85.50,Ana;Mihai;Ioana
```

## How it works

1. Amounts are stored as whole cents, which avoids floating-point errors.
2. Each person's balance is what they paid minus their share. Leftover cents
   go to the first participants listed.
3. The largest debtor repeatedly pays the largest creditor. This takes at most
   one payment fewer than the number of people, though it is not guaranteed to
   be the smallest possible number.

## Tests

```bash
python3 -m unittest discover -s tests -t .
```

## License

[MIT](LICENSE)
