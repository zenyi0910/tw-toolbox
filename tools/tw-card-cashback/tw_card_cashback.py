#!/usr/bin/env python3
"""信用卡回饋試算器（Taiwan credit-card cashback calculator).

方案資料在 data/cards.json（範例資料，可自行編輯）。
實際回饋以各銀行公告為準；本工具不連網、不抓銀行頁面。
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent / "data" / "cards.json"


def load_data(path: Path = DATA_PATH) -> dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def resolve_channel(data: dict, channel: str) -> str:
    """把使用者輸入（中文別名或英文代碼）對應到通路代碼。"""
    channels = data.get("channels", {})
    if channel in channels:
        return channel
    for code, aliases in channels.items():
        if channel in aliases:
            return code
    known = "、".join(f"{code}（{'/'.join(a)}）" for code, a in channels.items())
    raise ValueError(f"未知通路「{channel}」。可用通路：{known}")


def estimate(card: dict, channel_code: str, amount: float) -> dict:
    """試算單卡回饋：門檻未達為 0；回饋 = min(金額×回饋率, 上限)，無條件捨去至整數元。"""
    if amount < 0:
        raise ValueError("金額不可為負數")
    rate = card.get("channel_rates", {}).get(channel_code, card.get("base_rate", 0))
    min_spend = card.get("min_spend", 0) or 0
    cap = card.get("cap")
    eligible = amount >= min_spend
    raw = amount * rate if eligible else 0.0
    capped = cap is not None and raw > cap
    cashback = math.floor(min(raw, cap) if cap is not None else raw)
    return {
        "card": card["name"],
        "channel": channel_code,
        "amount": amount,
        "rate": rate,
        "eligible": eligible,
        "min_spend": min_spend,
        "cap": cap,
        "capped": capped,
        "requires_registration": bool(card.get("requires_registration")),
        "cashback": cashback,
        "effective_rate": (cashback / amount) if amount else 0.0,
        "notes": card.get("notes", ""),
    }


def rank(data: dict, channel: str, amount: float) -> list[dict]:
    code = resolve_channel(data, channel)
    results = [estimate(card, code, amount) for card in data.get("cards", [])]
    return sorted(results, key=lambda r: (-r["cashback"], -r["rate"], r["card"]))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="tw-card-cashback", description="信用卡回饋試算（範例方案，實際以銀行公告為準）"
    )
    parser.add_argument("--data", type=Path, default=DATA_PATH, help="方案 JSON 路徑")
    parser.add_argument("--json", action="store_true", help="以 JSON 輸出")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_calc = sub.add_parser("calc", help="指定通路與金額，試算各卡回饋並排序")
    p_calc.add_argument("--channel", required=True, help="通路，如 網購／超商／online")
    p_calc.add_argument("--amount", required=True, type=float, help="消費金額（新台幣）")
    sub.add_parser("list-cards", help="列出方案資料中的卡片")
    sub.add_parser("list-channels", help="列出可用通路")
    args = parser.parse_args(argv)
    try:
        data = load_data(args.data)
        if args.cmd == "calc":
            results = rank(data, args.channel, args.amount)
            if args.json:
                print(json.dumps(results, ensure_ascii=False, indent=2))
            else:
                print(f"通路「{args.channel}」消費 NT${args.amount:,.0f} 試算"
                      f"（範例資料日期 {data.get('sample_data_date', '未標示')}，實際以銀行公告為準）：")
                for i, r in enumerate(results, 1):
                    flags = []
                    if not r["eligible"]:
                        flags.append(f"未達門檻 NT${r['min_spend']:,.0f}")
                    if r["capped"]:
                        flags.append(f"已達上限 NT${r['cap']:,.0f}")
                    if r["requires_registration"]:
                        flags.append("需登錄")
                    suffix = f"  [{'; '.join(flags)}]" if flags else ""
                    print(f"{i}. {r['card']}：回饋 NT${r['cashback']:,} "
                          f"（名目 {r['rate']:.1%}，實得 {r['effective_rate']:.2%}）{suffix}")
        elif args.cmd == "list-cards":
            for card in data.get("cards", []):
                rates = "、".join(f"{k} {v:.1%}" for k, v in card.get("channel_rates", {}).items())
                print(f"- {card['name']}：基本 {card.get('base_rate', 0):.1%}"
                      + (f"；指定通路 {rates}" if rates else "")
                      + f"；上限 {card.get('cap') or '無'}；門檻 {card.get('min_spend', 0)}")
        elif args.cmd == "list-channels":
            for code, aliases in data.get("channels", {}).items():
                print(f"- {code}：{'、'.join(aliases)}")
    except (ValueError, FileNotFoundError, json.JSONDecodeError) as exc:
        print(f"錯誤：{exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    _code = main()
    if _code == 0:
        print("覺得好用，歡迎到 GitHub 點個 star ⭐ https://github.com/zenyi0910/tw-toolbox")
    raise SystemExit(_code)
