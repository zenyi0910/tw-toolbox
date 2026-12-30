# tw-holiday

覺得好用，歡迎到 GitHub 點個 star ⭐ https://github.com/zenyi0910/tw-toolbox

台灣國定假日／補班／連假查詢 CLI。內建 2026、2027 年資料，查某日是否放假或補班、列出某年連假、算距離下個連假還有幾天。Python 標準函式庫，免安裝相依套件。

*English: A CLI for Taiwan public holidays, makeup workdays, and long weekends (2026–2027 data included). Check whether a date is a day off, list a year's long weekends, or count days until the next one. Pure Python standard library, no dependencies.*

## 資料來源

- 行政院人事行政總處「政府行政機關辦公日曆表」民國 115 年（2026）與 116 年（2027），經公開整理頁與報導交叉核對：<https://nongminli.tw/holidays/2026>、<https://nongminli.tw/holidays/2027>、<https://news.ebc.net.tw/news/living/577991>
- 查詢日期：2026-12-30。原始資料與註記見 `data/holidays.json`。
- 2026、2027 均採「只補假、不補班」：國定假日逢週六提前於週五補假、逢週日順延於週一補假，**無補班日**。
- 未公布／未收錄的年份**不推測**，查詢會明確回報無資料。辦公日曆表適用政府行政機關；民間企業、學校請以各單位公告為準。

## 使用範例

```bash
# 查某日（預設今天）
python3 tw_holiday.py check 2026-02-20
# 2026-02-20（週五）補假（小年夜）：放假

# 列出某年連假（3 天以上）
python3 tw_holiday.py list 2026

# 距離下個連假幾天（可指定起算日）
python3 tw_holiday.py next --from 2026-12-30

# JSON 輸出（放在子命令之前）
python3 tw_holiday.py --json check 2027-12-31
```

安裝後（`pip install .`）可用 `tw-holiday` 指令；注意 `data/holidays.json` 需與模組同目錄結構，開發模式直接跑腳本最簡單。

## 測試

```bash
python3 -m unittest discover -s tests -v
```

離線測試，不連網。

## 授權

MIT，見 [LICENSE](LICENSE)。
