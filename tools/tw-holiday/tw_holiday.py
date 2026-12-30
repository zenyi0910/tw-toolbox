#!/usr/bin/env python3
"""台灣國定假日／補班查詢（Taiwan public-holiday lookup).

資料：行政院人事行政總處辦公日曆表（2026、2027），見 data/holidays.json。
未收錄年份不推測，一律回報「無資料」。
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date, timedelta
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent / "data" / "holidays.json"
WEEKDAYS = "一二三四五六日"


class NoDataError(LookupError):
    """查詢年份不在內建資料範圍內。"""


def load_data(path: Path = DATA_PATH) -> dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


class HolidayCalendar:
    def __init__(self, data: dict):
        self.data = data
        self.holidays: dict[date, str] = {}
        self.makeup_off: dict[date, str] = {}
        self.makeup_work: dict[date, str] = {}
        for year in data.get("years", {}).values():
            for key, target in (
                ("holidays", self.holidays),
                ("makeup_off", self.makeup_off),
                ("makeup_work", self.makeup_work),
            ):
                for item in year.get(key, []):
                    target[date.fromisoformat(item["date"])] = item["name"]
        self.years = sorted(int(y) for y in data.get("years", {}))

    @classmethod
    def from_file(cls, path: Path = DATA_PATH) -> "HolidayCalendar":
        return cls(load_data(path))

    def _require_year(self, year: int) -> None:
        if year not in self.years:
            raise NoDataError(
                f"{year} 年不在內建資料範圍（{self.years}）；"
                "官方辦公日曆表公布後請更新 data/holidays.json，本工具不推測未公布年份。"
            )

    def classify(self, day: date) -> dict:
        """回傳某日的放假／補班分類。跨年邊界（如 2027-12-31 補假）以日期本身所屬年份為準。"""
        self._require_year(day.year)
        if day in self.makeup_work:
            kind, name, is_off = "makeup_work", self.makeup_work[day], False
        elif day in self.holidays:
            kind, name, is_off = "holiday", self.holidays[day], True
        elif day in self.makeup_off:
            kind, name, is_off = "makeup_off", self.makeup_off[day], True
        elif day.weekday() >= 5:
            kind, name, is_off = "weekend", "週末", True
        else:
            kind, name, is_off = "workday", "一般上班日", False
        return {
            "date": day.isoformat(),
            "weekday": f"週{WEEKDAYS[day.weekday()]}",
            "kind": kind,
            "name": name,
            "is_off": is_off,
            "is_makeup_work": kind == "makeup_work",
        }

    def _is_off(self, day: date) -> bool:
        # 連假掃描可跨到資料年份外緣的週末（如 2028-01-01/02 週六日），
        # 此時只認週末與已知補假，不宣稱該年假日資料。
        if day in self.makeup_work:
            return False
        return day in self.holidays or day in self.makeup_off or day.weekday() >= 5

    def long_weekends(self, year: int, min_days: int = 3) -> list[dict]:
        """列出該年 >= min_days 天的連續放假段（含週末與補假）。"""
        self._require_year(year)
        result, day = [], date(year, 1, 1)
        # 若元旦已在連假中，往前回溯段首
        while self._is_off(day - timedelta(days=1)):
            day -= timedelta(days=1)
        while day.year <= year:
            if not self._is_off(day):
                day += timedelta(days=1)
                continue
            start = day
            while self._is_off(day):
                day += timedelta(days=1)
            end = day - timedelta(days=1)
            length = (end - start).days + 1
            names = []
            cursor = start
            while cursor <= end:
                name = self.holidays.get(cursor) or self.makeup_off.get(cursor)
                if name and name not in names:
                    names.append(name)
                cursor += timedelta(days=1)
            if length >= min_days and start.year == year:
                result.append(
                    {
                        "start": start.isoformat(),
                        "end": end.isoformat(),
                        "days": length,
                        "names": names,
                    }
                )
        return result

    def next_long_weekend(self, from_day: date) -> dict:
        """距離下一個（或進行中的）連假幾天。"""
        self._require_year(from_day.year)
        candidates = []
        for year in self.years:
            if year >= from_day.year:
                candidates.extend(self.long_weekends(year))
        for seg in candidates:
            start, end = date.fromisoformat(seg["start"]), date.fromisoformat(seg["end"])
            if end >= from_day:
                return {
                    **seg,
                    "from": from_day.isoformat(),
                    "days_until": max(0, (start - from_day).days),
                    "in_progress": start <= from_day <= end,
                }
        raise NoDataError(
            f"{from_day} 之後在內建資料（{self.years}）中已無連假；請等官方公布新年度辦公日曆表。"
        )


def _print(obj, as_json: bool, text: str) -> None:
    print(json.dumps(obj, ensure_ascii=False, indent=2) if as_json else text)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="tw-holiday", description="台灣國定假日／補班／連假查詢（2026–2027）"
    )
    parser.add_argument("--json", action="store_true", help="以 JSON 輸出")
    sub = parser.add_subparsers(dest="cmd")
    p_check = sub.add_parser("check", help="查某日是否放假／補班（預設今天）")
    p_check.add_argument("date", nargs="?", help="YYYY-MM-DD")
    p_list = sub.add_parser("list", help="列出某年連假")
    p_list.add_argument("year", nargs="?", type=int, help="西元年，預設今年")
    p_next = sub.add_parser("next", help="距離下個連假幾天")
    p_next.add_argument("--from", dest="from_date", help="起算日 YYYY-MM-DD，預設今天")
    args = parser.parse_args(argv)
    cal = HolidayCalendar.from_file()
    try:
        if args.cmd in (None, "check"):
            day = date.fromisoformat(args.date) if getattr(args, "date", None) else date.today()
            info = cal.classify(day)
            status = "放假" if info["is_off"] else ("補班日（要上班）" if info["is_makeup_work"] else "上班日")
            _print(info, args.json, f"{info['date']}（{info['weekday']}）{info['name']}：{status}")
        elif args.cmd == "list":
            year = args.year or date.today().year
            segs = cal.long_weekends(year)
            text = "\n".join(
                f"{s['start']} ～ {s['end']}  共 {s['days']} 天  {'、'.join(s['names'])}" for s in segs
            ) or f"{year} 年無 3 天以上連假"
            _print(segs, args.json, f"{year} 年連假（3 天以上，共 {len(segs)} 段）：\n{text}")
        elif args.cmd == "next":
            from_day = date.fromisoformat(args.from_date) if args.from_date else date.today()
            nxt = cal.next_long_weekend(from_day)
            if nxt["in_progress"]:
                text = f"現在就在連假中：{nxt['start']} ～ {nxt['end']}（共 {nxt['days']} 天，{'、'.join(nxt['names'])}）"
            else:
                text = (
                    f"下個連假：{nxt['start']} ～ {nxt['end']}（共 {nxt['days']} 天，"
                    f"{'、'.join(nxt['names'])}），距離 {nxt['from']} 還有 {nxt['days_until']} 天"
                )
            _print(nxt, args.json, text)
    except (NoDataError, ValueError) as exc:
        print(f"錯誤：{exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    _code = main()
    if _code == 0:
        print("覺得好用，歡迎到 GitHub 點個 star ⭐ https://github.com/zenyi0910/tw-toolbox")
    raise SystemExit(_code)
