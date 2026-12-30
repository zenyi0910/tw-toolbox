#!/usr/bin/env python3
"""台鐵誤點查詢（Taiwan Railway delay lookup).

即時資料來源：交通部 TDX 運輸資料流通服務平臺的臺鐵車站即時看板
（Rail/TRA/LiveBoard），需自行申請 TDX 會員金鑰（Client ID / Secret），
以環境變數 TDX_CLIENT_ID、TDX_CLIENT_SECRET 提供。
沒有金鑰、或抓取失敗時，本工具誠實降級：說明無法取得即時資料並附官方查詢連結，
絕不編造誤點分鐘數。離線可用 --file 解析已存下的 TDX JSON / HTML 看板。
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

TDX_TOKEN_URL = "https://tdx.transportdata.tw/auth/realms/TDXConnect/protocol/openid-connect/token"
TDX_LIVEBOARD_URL = "https://tdx.transportdata.tw/api/basic/v2/Rail/TRA/LiveBoard/Station/{station_id}"
OFFICIAL_LINKS = [
    ("臺鐵官網（列車時刻／車次查詢）", "https://www.railway.gov.tw/"),
    ("交通部 TDX 運輸資料流通服務平臺（申請 API 金鑰）", "https://tdx.transportdata.tw/"),
]
# 僅收錄已查證的車站代碼；其餘車站請用 --station-id（代碼見 TDX 車站資料）。
KNOWN_STATIONS = {"臺北": "1000", "台北": "1000"}


class LiveDataUnavailable(RuntimeError):
    """無法取得即時資料（無金鑰或抓取失敗）；呼叫端應降級顯示連結。"""


def _zh(value) -> str:
    if isinstance(value, dict):
        return value.get("Zh_tw") or value.get("En") or ""
    return str(value or "")


def parse_liveboard(data) -> list[dict]:
    """解析 TDX LiveBoard JSON（list，或含 StationLiveBoards 的 dict）。

    只擷取來源實際提供的欄位；缺欄位留空/None，不推測。
    """
    if isinstance(data, dict):
        rows = (
            data.get("StationLiveBoards")
            or data.get("LiveBoards")
            or data.get("data")
            or []
        )
    elif isinstance(data, list):
        rows = data
    else:
        raise ValueError("無法辨識的 LiveBoard 資料格式（預期 JSON list 或 dict）")
    result = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        delay = row.get("DelayTime")
        result.append(
            {
                "train_no": str(row.get("TrainNo", "")),
                "train_type": _zh(row.get("TrainTypeName")),
                "station": _zh(row.get("StationName")),
                "ending_station": _zh(row.get("EndingStationName")),
                "direction": row.get("Direction"),
                "scheduled_arrival": row.get("ScheduledArrivalTime"),
                "scheduled_departure": row.get("ScheduledDepartureTime"),
                "delay_minutes": int(delay) if delay is not None else None,
                "update_time": row.get("UpdateTime"),
            }
        )
    return result


class _TableParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows: list[list[str]] = []
        self._row: list[str] | None = None
        self._cell: list[str] | None = None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self._row = []
        elif tag in ("td", "th") and self._row is not None:
            self._cell = []

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self._cell is not None and self._row is not None:
            self._row.append("".join(self._cell).strip())
            self._cell = None
        elif tag == "tr" and self._row is not None:
            if self._row:
                self.rows.append(self._row)
            self._row = None

    def handle_data(self, data):
        if self._cell is not None:
            self._cell.append(data)


_DELAY_RE = re.compile(r"(?:晚|誤點|延誤)\s*(\d+)\s*分")
_TRAIN_RE = re.compile(r"^\d{1,5}[A-Z]?$")


def parse_html_board(html: str) -> list[dict]:
    """解析 HTML 看板表格：以「晚 N 分／準點」判讀誤點，找不到的列跳過。"""
    parser = _TableParser()
    parser.feed(html)
    result = []
    for cells in parser.rows:
        text = " ".join(cells)
        delay_match = _DELAY_RE.search(text)
        if delay_match:
            delay: int | None = int(delay_match.group(1))
        elif "準點" in text:
            delay = 0
        else:
            continue
        train_no = next((c for c in cells if _TRAIN_RE.match(c)), "")
        if not train_no:
            continue
        result.append(
            {
                "train_no": train_no,
                "train_type": "",
                "station": "",
                "ending_station": "",
                "direction": None,
                "scheduled_arrival": None,
                "scheduled_departure": None,
                "delay_minutes": delay,
                "update_time": None,
                "raw": cells,
            }
        )
    return result


def fetch_liveboard(station_id: str, timeout: float = 15.0) -> list[dict]:
    """以 TDX 金鑰抓即時看板；無金鑰或任何失敗都拋 LiveDataUnavailable。"""
    client_id = os.environ.get("TDX_CLIENT_ID")
    client_secret = os.environ.get("TDX_CLIENT_SECRET")
    if not client_id or not client_secret:
        raise LiveDataUnavailable(
            "未設定 TDX_CLIENT_ID / TDX_CLIENT_SECRET，無法取得即時誤點資料。"
            "請至 TDX 平臺註冊並申請 API 金鑰後再試；本工具不會在沒有資料時編造誤點。"
        )
    try:
        token_req = urllib.request.Request(
            TDX_TOKEN_URL,
            data=urllib.parse.urlencode(
                {
                    "grant_type": "client_credentials",
                    "client_id": client_id,
                    "client_secret": client_secret,
                }
            ).encode(),
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        with urllib.request.urlopen(token_req, timeout=timeout) as resp:
            token = json.load(resp)["access_token"]
        url = TDX_LIVEBOARD_URL.format(station_id=urllib.parse.quote(station_id))
        url += "?" + urllib.parse.urlencode({"$format": "JSON"})
        req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            payload = json.load(resp)
    except (urllib.error.URLError, KeyError, ValueError, TimeoutError) as exc:
        raise LiveDataUnavailable(f"TDX 即時資料抓取失敗（{exc}），無法確認目前誤點狀況。") from exc
    return parse_liveboard(payload)


def filter_board(rows: list[dict], train_no: str | None, min_delay: int | None) -> list[dict]:
    if train_no:
        rows = [r for r in rows if r["train_no"] == str(train_no)]
    if min_delay is not None:
        rows = [r for r in rows if (r["delay_minutes"] or 0) >= min_delay]
    return rows


def format_board(rows: list[dict]) -> str:
    if not rows:
        return "看板目前沒有符合條件的列車（這不代表全線準點，請以官方資訊為準）。"
    lines = []
    for r in rows:
        delay = r["delay_minutes"]
        delay_text = "誤點資料缺漏" if delay is None else ("準點" if delay == 0 else f"晚 {delay} 分")
        parts = [f"{r['train_no']} 次"]
        if r["train_type"]:
            parts.append(r["train_type"])
        if r["ending_station"]:
            parts.append(f"往{r['ending_station']}")
        if r["scheduled_departure"]:
            parts.append(f"表定開 {r['scheduled_departure']}")
        elif r["scheduled_arrival"]:
            parts.append(f"表定到 {r['scheduled_arrival']}")
        parts.append(delay_text)
        lines.append("  ".join(parts))
    return "\n".join(lines)


def print_degraded(reason: str) -> None:
    print(f"無法取得即時誤點資料：{reason}", file=sys.stderr)
    print("請改用官方管道查詢：", file=sys.stderr)
    for label, url in OFFICIAL_LINKS:
        print(f"- {label}：{url}", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="tw-tra-delay", description="台鐵誤點查詢（TDX 即時看板；無金鑰時誠實降級）"
    )
    parser.add_argument("--json", action="store_true", help="以 JSON 輸出")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_board = sub.add_parser("board", help="查車站即時看板誤點")
    p_board.add_argument("--station", help="車站名稱（目前內建：臺北；其他車站請用 --station-id）")
    p_board.add_argument("--station-id", help="TDX 車站代碼，如臺北站 1000")
    p_board.add_argument("--train", help="只看特定車次")
    p_board.add_argument("--min-delay", type=int, help="只看誤點 >= N 分鐘")
    p_board.add_argument("--file", type=Path, help="離線解析已存下的 TDX JSON / HTML 看板檔")
    sub.add_parser("links", help="列出官方查詢連結")
    args = parser.parse_args(argv)

    if args.cmd == "links":
        for label, url in OFFICIAL_LINKS:
            print(f"- {label}：{url}")
        return 0

    try:
        if args.file:
            text = args.file.read_text(encoding="utf-8")
            rows = (
                parse_liveboard(json.loads(text))
                if args.file.suffix.lower() == ".json"
                else parse_html_board(text)
            )
        else:
            station_id = args.station_id or KNOWN_STATIONS.get(args.station or "")
            if not station_id:
                print_degraded(
                    "未提供可辨識的車站代碼（內建僅臺北站 1000；"
                    "其他車站請查 TDX 車站資料後以 --station-id 指定）。"
                )
                return 2
            rows = fetch_liveboard(station_id)
    except LiveDataUnavailable as exc:
        print_degraded(str(exc))
        return 2
    except (OSError, ValueError) as exc:
        print(f"錯誤：{exc}", file=sys.stderr)
        return 2

    rows = filter_board(rows, args.train, args.min_delay)
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    else:
        print(format_board(rows))
    return 0


if __name__ == "__main__":
    _code = main()
    if _code == 0:
        print("覺得好用，歡迎到 GitHub 點個 star ⭐ https://github.com/zenyi0910/tw-toolbox")
    raise SystemExit(_code)
