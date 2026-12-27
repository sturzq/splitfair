#!/usr/bin/env python3
"""splitfair: work out who owes whom after shared expenses."""

import argparse
import csv
import sys
from collections import defaultdict
from decimal import Decimal, InvalidOperation


def parse_amount(text):
    """Turn a string such as '12.50' into an integer number of cents."""
    try:
        value = Decimal(text.strip())
    except InvalidOperation:
        raise ValueError(f"invalid amount: {text!r}") from None
    if not value.is_finite() or value <= 0:
        raise ValueError(f"amount must be a positive number: {text!r}")
    cents = value * 100
    if cents != cents.to_integral_value():
        raise ValueError(f"amount has more than two decimals: {text!r}")
    return int(cents)


def compute_balances(expenses):
    """Return {person: cents}. Positive means the person is owed money.

    Each expense is (payer, cents, participants). Leftover cents from an
    uneven split go to the first participants, one cent each.
    """
    balances = defaultdict(int)
    for payer, cents, participants in expenses:
        if not participants:
            raise ValueError("an expense needs at least one participant")
        if len(set(participants)) != len(participants):
            raise ValueError("a participant is listed twice")
        share, leftover = divmod(cents, len(participants))
        balances[payer] += cents
        for index, person in enumerate(participants):
            balances[person] -= share + (1 if index < leftover else 0)
    return dict(balances)


def settle(balances):
    """Return a short list of (debtor, creditor, cents) payments.

    Repeatedly matches the largest debtor with the largest creditor. This
    needs at most n - 1 payments, though not always the fewest possible.
    """
    remaining = {name: value for name, value in balances.items() if value}
    payments = []
    while remaining:
        creditor = max(remaining, key=lambda n: (remaining[n], n))
        debtor = min(remaining, key=lambda n: (remaining[n], n))
        amount = min(remaining[creditor], -remaining[debtor])
        payments.append((debtor, creditor, amount))
        remaining[creditor] -= amount
        remaining[debtor] += amount
        for name in (creditor, debtor):
            if remaining.get(name) == 0:
                del remaining[name]
    return payments


def load_expenses(lines):
    """Read CSV rows with columns: payer, amount, participants (';' separated)."""
    reader = csv.DictReader(lines)
    required = {"payer", "amount", "participants"}
    if not required <= set(reader.fieldnames or []):
        raise ValueError("CSV needs the columns: payer, amount, participants")
    expenses = []
    for row in reader:
        try:
            payer = (row["payer"] or "").strip()
            if not payer:
                raise ValueError("payer is empty")
            amount = parse_amount(row["amount"] or "")
            names = (row["participants"] or "").split(";")
            people = [n.strip() for n in names if n.strip()]
            if not people:
                raise ValueError("no participants")
            if len(set(people)) != len(people):
                raise ValueError("a participant is listed twice")
        except ValueError as error:
            raise ValueError(f"line {reader.line_num}: {error}") from None
        expenses.append((payer, amount, people))
    return expenses


def main(argv=None):
    parser = argparse.ArgumentParser(description="Split shared expenses fairly.")
    parser.add_argument("file", help="CSV file of expenses")
    args = parser.parse_args(argv)
    try:
        with open(args.file, newline="", encoding="utf-8-sig") as handle:
            payments = settle(compute_balances(load_expenses(handle)))
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    if not payments:
        print("Everyone is settled up.")
    for debtor, creditor, cents in payments:
        print(f"{debtor} pays {creditor} {cents // 100}.{cents % 100:02d}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
