# tw-card-cashback

覺得好用，歡迎到 GitHub 點個 star ⭐ https://github.com/zenyi0910/tw-toolbox

信用卡回饋試算器 CLI。輸入通路與金額，依方案資料試算各卡回饋並排序，含回饋上限、消費門檻、是否需登錄。Python 標準函式庫，免安裝相依套件。

*English: A credit-card cashback calculator CLI. Give it a merchant category and an amount; it estimates each card's cashback (with caps, minimum-spend thresholds, and registration flags) and ranks them. Pure Python standard library, no dependencies.*

## ⚠️ 資料說明（重要）

- `data/cards.json` 是**範例資料**（標示日期：2026-12-30），依公開常見的回饋結構編寫：指定通路加碼、基本回饋、月回饋上限、單筆門檻、需登錄。範例卡名為示意，**非任何銀行現行公告**。
- **實際回饋率、上限、門檻、登錄資格與活動期間，一律以各銀行公告為準。** 請把 `data/cards.json` 改成你自己卡片的公告數字後再試算。
- 試算規則：未達門檻回饋為 0；回饋 = min(金額 × 回饋率, 上限)，無條件捨去至整數元。海外手續費、點數換算、回饋入帳時間等未計入。

## 使用範例

```bash
# 指定通路與金額試算並排序
python3 tw_card_cashback.py calc --channel 網購 --amount 10000
python3 tw_card_cashback.py calc --channel 超商 --amount 500

# 列出可用通路／方案卡片
python3 tw_card_cashback.py list-channels
python3 tw_card_cashback.py list-cards

# 自訂方案檔 + JSON 輸出
python3 tw_card_cashback.py --data my-cards.json --json calc --channel online --amount 3000
```

通路可用中文別名（網購、超商、超市、百貨、餐飲、交通、旅遊、一般）或英文代碼（`online`、`convenience`、`supermarket`、`department`、`dining`、`transport`、`travel`、`general`）。

## 編輯方案資料

`data/cards.json` 每張卡欄位：`name`、`base_rate`（基本回饋率，小數）、`channel_rates`（通路代碼 → 回饋率）、`cap`（回饋上限，`null` = 無上限）、`cap_period`、`min_spend`（單筆門檻）、`requires_registration`、`notes`。

## 測試

```bash
python3 -m unittest discover -s tests -v
```

離線測試，不連網。

## 授權

MIT，見 [LICENSE](LICENSE)。
