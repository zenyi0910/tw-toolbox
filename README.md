# 🧰 tw-toolbox — 台灣生活工具箱

[![GitHub stars](https://img.shields.io/github/stars/zenyi0910/tw-toolbox?style=flat-square&logo=github)](https://github.com/zenyi0910/tw-toolbox/stargazers)
[![License: MIT](https://img.shields.io/github/license/zenyi0910/tw-toolbox?style=flat-square)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Last commit](https://img.shields.io/github/last-commit/zenyi0910/tw-toolbox?style=flat-square)](https://github.com/zenyi0910/tw-toolbox/commits)

**發票對獎、連假查詢、信用卡回饋試算、台鐵誤點——七個免安裝的 Python CLI（四個台灣生活＋三個全球通用：終端機寵物、番茄鐘、密碼產生器），加上八個給 AI agent 的台灣生活／Muse skill。clone 下來就能跑，不用 `pip install`、不用裝套件。**

*Taiwan life utilities + AI agent skills: invoice prize checking, public holidays, credit-card cashback estimates, TRA delays — plus a terminal pet, a Pomodoro timer, and a local password generator for everyone. Stdlib-only Python CLIs — clone and run, nothing to install.*

[快速開始](#快速開始) · [Demo](#demo) · [工具](#工具-tools) · [Skills](#skills) · [限制與資料說明](#限制與資料說明) · [授權](#授權-license)

## 快速開始

一行 clone + 執行（查下個連假還有幾天）：

```bash
git clone https://github.com/zenyi0910/tw-toolbox.git && cd tw-toolbox && python3 tools/tw-holiday/tw_holiday.py next
```

需要 Python 3.10 以上（`tw-invoice-checker` 單獨使用只需 3.9+）。全部工具只用 Python 標準函式庫，沒有第三方相依套件。

安裝 skills（給 Claude Code、Codex 等支援 `SKILL.md` 的 agent）：

```bash
npx skills add zenyi0910/tw-toolbox --full-depth
```

> 上面這行用 [skills CLI](https://skills.sh) 掃描 repo 內的 skill；若你的 agent 沒找到，或你不想用 npx，clone 後一行複製也行（把最後的路徑換成你的 skills 目錄，例：`~/.claude/skills/`）：
>
> ```bash
> cp -r skills/tw-life/*/ skills/muse/*/ ~/.claude/skills/
> ```

## Demo

以下都是實際執行輸出（2026-12-30）：

```console
$ python3 tools/tw-holiday/tw_holiday.py next --from 2026-12-30
下個連假：2027-01-01 ～ 2027-01-03（共 3 天，開國紀念日），距離 2026-12-30 還有 2 天

$ python3 tools/tw-card-cashback/tw_card_cashback.py calc --channel 網購 --amount 10000
通路「網購」消費 NT$10,000 試算（範例資料日期 2026-12-30，實際以銀行公告為準）：
1. 範例卡 A（網購加碼型）：回饋 NT$300 （名目 3.0%，實得 3.00%）  [需登錄]
2. 範例卡 B（無腦基本回饋型）：回饋 NT$120 （名目 1.2%，實得 1.20%）
3. 範例卡 E（旅遊海外型）：回饋 NT$100 （名目 1.0%，實得 1.00%）
4. 範例卡 D（百貨餐飲型）：回饋 NT$60 （名目 0.6%，實得 0.60%）
5. 範例卡 C（超商超市型）：回饋 NT$30 （名目 0.3%，實得 0.30%）  [需登錄]

$ python3 tools/tw-tra-delay/tw_tra_delay.py board --file tools/tw-tra-delay/tests/fixtures/liveboard.json --min-delay 5
123 次  自強  往高雄  表定開 10:10  晚 12 分
```

（台鐵那行是離線解析測試 fixture 的示範；即時查詢需自備 TDX API 金鑰，見下方限制。統一發票對獎需連網抓財政部中獎號碼，範例見 [tools/tw-invoice-checker](tools/tw-invoice-checker/)。）

<!--
  Demo GIF 預留位置：錄一段 10–20 秒終端機操作（建議依序跑 tw-holiday next、
  tw-card-cashback calc、tw-invoice-checker 末三碼對獎），可用 asciinema + agg
  或 VHS 產生 GIF，存成 docs/demo.gif 後，把下面這行取消註解即可：
  ![tw-toolbox demo](docs/demo.gif)
-->

## 工具 Tools

| 工具 | 做什麼 | 連網／金鑰 | 範例 |
| --- | --- | --- | --- |
| [tw-invoice-checker](tools/tw-invoice-checker/) | 統一發票對獎：輸入完整 8 碼或末三碼，自動抓財政部中獎號碼比對獎金 | 需連網 | `python3 tools/tw-invoice-checker/tw_invoice_checker.py 017 999` |
| [tw-holiday](tools/tw-holiday/) | 國定假日／補班／連假查詢（內建 2026–2027）：某日是否放假、連假列表、距下個連假幾天 | 離線 | `python3 tools/tw-holiday/tw_holiday.py check 2027-01-01` |
| [tw-card-cashback](tools/tw-card-cashback/) | 信用卡回饋試算：輸入通路與金額，含上限／門檻／需登錄，試算各卡並排序（資料檔可自行編輯） | 離線 | `python3 tools/tw-card-cashback/tw_card_cashback.py calc --channel 超商 --amount 500` |
| [tw-tra-delay](tools/tw-tra-delay/) | 台鐵誤點查詢：解析 TDX 車站即時看板，也可離線解析已存下的看板檔 | 即時查詢需自備 TDX 金鑰 | `python3 tools/tw-tra-delay/tw_tra_delay.py links` |
| [cute-pet](tools/cute-pet/) | 🐱 A tiny virtual pet in your terminal：領養貓／狗／兔／狐，餵食、玩耍、ASCII 眨眼動畫，狀態存本機（英文 README） | 離線 | `python3 tools/cute-pet/cute_pet.py adopt --name Mochi --species cat` |
| [pomodoro](tools/pomodoro/) | 🍅 Pomodoro focus timer：專注／休息計時、進度條、終端機 bell、本機專注紀錄與 stats（英文 README） | 離線 | `python3 tools/pomodoro/pomodoro.py start --task "write the report"` |
| [password-gen](tools/password-gen/) | 🔐 Strong passwords & passphrases, generated locally：CSPRNG 產生、通關密語、離線強度檢查（英文 README） | 離線 | `python3 tools/password-gen/password_gen.py generate --length 20` |

每個工具都有離線 unittest（七個工具合計 68 個，`python3 -m unittest discover -s tests`，不連網）。

## Skills

每個 skill 是一個子目錄，內含一份 `SKILL.md`，以繁體中文撰寫，整理自實際使用經驗。

### 台灣生活（[skills/tw-life/](skills/tw-life/)）

| Skill | 用途 |
| --- | --- |
| [esun-campaign-registration](skills/tw-life/esun-campaign-registration/SKILL.md) | 玉山信用卡活動登錄：準時登錄、單一排程跑全部活動、佇列管理、失敗分析 |
| [credit-card-channel-cashback](skills/tw-life/credit-card-channel-cashback/SKILL.md) | 信用卡通路回饋查詢：哪張卡、綁哪個支付、幾趴、要不要登錄、額滿沒（每次即時查證） |
| [tra-delay-analysis](skills/tw-life/tra-delay-analysis/SKILL.md) | 台鐵誤點分析：查當天方向與上游班次、事故路段新聞，不只看官方「運行正常」 |
| [tw-invoice-check](skills/tw-life/tw-invoice-check/SKILL.md) | 統一發票對獎：抓財政部中獎號碼、末三碼快速對獎、雲端專屬獎說明 |

### Muse 實用（[skills/muse/](skills/muse/)）

| Skill | 用途 |
| --- | --- |
| [schedule-script-gate](skills/muse/schedule-script-gate/SKILL.md) | 排程改腳本 gate 省用量：無事靜默結束，gate 出錯 fail-open |
| [opening-time-runbook](skills/muse/opening-time-runbook/SKILL.md) | 搶票／登錄／訂位準時流程：預載、預決定備選；需接手付款的任務絕不用排程 |
| [third-party-skill-evaluation](skills/muse/third-party-skill-evaluation/SKILL.md) | 第三方 skill 完整評估：版本、依賴、硬體、API key、可用比例，不適合就不列 |
| [tappable-confirmations](skills/muse/tappable-confirmations/SKILL.md) | 確認用可點選項：一次一個決策，不叫使用者打確認句 |

## 限制與資料說明

誠實講清楚，免得你白跑一趟：

- **tw-card-cashback 的 `data/cards.json` 是範例資料**（範例卡名為示意，非任何銀行現行公告）。把數字改成你自己卡片的公告回饋率、上限、門檻後再試算；實際回饋一律以各銀行公告為準。
- **tw-tra-delay 即時查詢需要你自己申請的 TDX API 金鑰**。沒有金鑰或抓取失敗時，它不會編造誤點——會說明原因、附官方查詢連結，並以結束碼 2 退出。
- **tw-holiday 只內建 2026–2027 年資料**（行政院人事行政總處辦公日曆表）；未收錄的年份不推測，會明確回報無資料。民間企業、學校請以各單位公告為準。
- **tw-invoice-checker 只比對一般獎項**（特別獎～六獎），不含雲端發票專屬獎；領獎資格以財政部公告為準。

## 授權 License

MIT，見 [LICENSE](LICENSE)。全部開源、免費，歡迎 fork 改成你自己的版本。

覺得有用的話，給個 [star ⭐](https://github.com/zenyi0910/tw-toolbox) 能讓更多台灣人找到這個工具箱；遇到問題或想要新工具，也歡迎開 issue。
