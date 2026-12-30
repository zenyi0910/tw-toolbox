#!/usr/bin/env python3
"""Taiwan uniform invoice (統一發票) prize checker CLI.

Fetches the winning numbers published by Taiwan's Ministry of Finance
(eTax Portal) and compares them against invoice numbers you provide.

No third-party dependencies; Python 3.9+ standard library only.
"""
from __future__ import annotations

import argparse
import re
import sys
import urllib.request
from dataclasses import dataclass

# Ministry of Finance eTax Portal — uniform invoice winning numbers.
# The Chinese page lists the latest period; numbers are 8-digit strings.
ETAX_URL = "https://www.etax.nat.gov.tw/etwmain/etw183w"

# Prize table: (name_zh, name_en, amount_ntd, matched_digits)
# Special/Grand require all 8 digits. First-prize numbers also determine
# 2nd-6th prizes by matching the last 7/6/5/4/3 digits.
PRIZES = [
    ("特別獎", "Special Prize", 10_000_000, 8),
    ("特獎", "Grand Prize", 2_000_000, 8),
    ("頭獎", "First Prize", 200_000, 8),
    ("二獎", "Second Prize", 40_000, 7),
    ("三獎", "Third Prize", 10_000, 6),
    ("四獎", "Fourth Prize", 4_000, 5),
    ("五獎", "Fifth Prize", 1_000, 4),
    ("六獎", "Sixth Prize", 200, 3),
]


@dataclass
class WinningNumbers:
    special: str
    grand: str
    first: list[str]  # usually 3 numbers
    period: str = ""


@dataclass
class PrizeResult:
    invoice: str
    prize_zh: str
    prize_en: str
    amount: int
    matched_digits: int
    winning_number: str


def normalize_invoice(raw: str) -> str:
    """Strip an optional 2-letter prefix and non-digits; return digits only."""
    digits = re.sub(r"\D", "", raw.strip().upper())
    return digits


def check_invoice(invoice: str, winning: WinningNumbers) -> PrizeResult | None:
    """Return the best prize for a full 8-digit invoice number, or None."""
    digits = normalize_invoice(invoice)
    if len(digits) != 8:
        raise ValueError(f"invoice number must be 8 digits, got {invoice!r}")

    if digits == winning.special:
        return PrizeResult(digits, *PRIZES[0][:3], 8, winning.special)
    if digits == winning.grand:
        return PrizeResult(digits, *PRIZES[1][:3], 8, winning.grand)

    best: PrizeResult | None = None
    for number in winning.first:
        for name_zh, name_en, amount, need in PRIZES[2:]:
            if digits[-need:] == number[-need:]:
                if best is None or amount > best.amount:
                    best = PrizeResult(digits, name_zh, name_en, amount, need, number)
                break  # longest match for this number found
    return best


def check_last_three(last_three: str, winning: WinningNumbers) -> list[str]:
    """Quick check: which first-prize numbers end with these 3 digits?

    A match means at least the Sixth Prize (NT$200); check the full
    number to see if it wins more.
    """
    digits = normalize_invoice(last_three)
    if len(digits) != 3:
        raise ValueError(f"expected 3 digits, got {last_three!r}")
    return [n for n in winning.first if n.endswith(digits)]


def parse_winning_numbers(html: str) -> WinningNumbers:
    """Extract winning numbers from the eTax Portal page HTML.

    The page labels rows 特別獎 / 特獎 / 頭獎 followed by 8-digit numbers.
    Parsing is deliberately tolerant of markup changes: it looks for the
    label, then collects the next 8-digit sequences.
    """
    text = re.sub(r"<[^>]+>", " ", html)
    text = re.sub(r"\s+", " ", text)

    def numbers_after(label: str, count: int) -> list[str]:
        idx = text.find(label)
        if idx == -1:
            raise ValueError(f"label {label!r} not found on page")
        found = re.findall(r"\b\d{8}\b", text[idx:idx + 2000])
        if len(found) < count:
            raise ValueError(f"expected {count} numbers after {label!r}, got {found}")
        return found[:count]

    special = numbers_after("特別獎", 1)[0]
    grand = numbers_after("特獎", 1)[0]
    first = numbers_after("頭獎", 3)

    period_match = re.search(r"(\d{2,3})\s*年\s*(\d{1,2})\s*[-~至]\s*(\d{1,2})\s*月", text)
    period = ""
    if period_match:
        period = f"{period_match.group(1)}年{period_match.group(2)}-{period_match.group(3)}月"
    return WinningNumbers(special=special, grand=grand, first=first, period=period)


def _fetch(url: str, timeout: int) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": "tw-invoice-checker"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read().decode("utf-8", errors="replace")


def fetch_winning_numbers(url: str = ETAX_URL, timeout: int = 15) -> WinningNumbers:
    """Fetch the latest period's winning numbers.

    The eTax list page links each period to a detail page such as
    /etw-main/ETW183W2_11509 (ROC year 115, Sep-Oct). We follow the
    first (latest) such link, then parse the detail page.
    """
    html = _fetch(url, timeout)
    try:
        return parse_winning_numbers(html)
    except ValueError:
        pass  # list page: follow the latest period's detail link
    match = re.search(r'href="[^"]*?(ETW183W2_\d+)"', html)
    if not match:
        raise ValueError("could not find the latest period link on the eTax page")
    detail_url = "https://www.etax.nat.gov.tw/etw-main/" + match.group(1)
    return parse_winning_numbers(_fetch(detail_url, timeout))


def format_result(result: PrizeResult | None, invoice: str) -> str:
    if result is None:
        return f"{invoice}: 未中獎 (no prize)"
    return (
        f"{result.invoice}: {result.prize_zh} {result.prize_en} "
        f"NT${result.amount:,} (matched last {result.matched_digits} digits "
        f"of {result.winning_number})"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="tw-invoice-checker",
        description="Check Taiwan uniform invoice numbers against the "
                    "Ministry of Finance winning numbers.",
    )
    parser.add_argument("invoices", nargs="*",
                        help="8-digit invoice numbers, or 3-digit suffixes for a quick check")
    parser.add_argument("--numbers", action="store_true",
                        help="only print the current winning numbers")
    parser.add_argument("--url", default=ETAX_URL, help="winning-numbers page URL")
    args = parser.parse_args(argv)

    try:
        winning = fetch_winning_numbers(args.url)
    except Exception as exc:  # network or page-format change
        print(f"無法取得中獎號碼 (failed to fetch winning numbers): {exc}", file=sys.stderr)
        print(f"請至財政部稅務入口網確認: {args.url}", file=sys.stderr)
        return 1

    if winning.period:
        print(f"期別 Period: {winning.period}")
    print(f"特別獎 Special: {winning.special}")
    print(f"特獎 Grand: {winning.grand}")
    print(f"頭獎 First: {', '.join(winning.first)}")
    if args.numbers or not args.invoices:
        return 0

    print()
    for raw in args.invoices:
        digits = normalize_invoice(raw)
        try:
            if len(digits) == 3:
                hits = check_last_three(digits, winning)
                if hits:
                    print(f"末三碼 {digits}: 可能中獎 (possible prize, at least NT$200) — "
                          f"頭獎號碼 {', '.join(hits)}，請輸入完整 8 碼確認")
                else:
                    print(f"末三碼 {digits}: 未中獎 (no prize)")
            else:
                print(format_result(check_invoice(digits, winning), digits))
        except ValueError as exc:
            print(f"{raw}: {exc}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    _code = main()
    if _code == 0:
        print("覺得好用，歡迎到 GitHub 點個 star ⭐ https://github.com/zenyi0910/tw-toolbox")
    raise SystemExit(_code)
