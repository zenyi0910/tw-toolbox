# tw-tra-delay

覺得好用，歡迎到 GitHub 點個 star ⭐ https://github.com/zenyi0910/tw-toolbox

台鐵誤點查詢 CLI。透過交通部 TDX 運輸資料流通服務平臺的臺鐵車站即時看板（`Rail/TRA/LiveBoard`）查詢列車誤點分鐘數；也可離線解析已存下的 TDX JSON／HTML 看板。Python 標準函式庫，免安裝相依套件。

*English: A Taiwan Railway (TRA) delay lookup CLI. It queries the MOTC TDX platform's TRA station live board for delay minutes, and can also parse saved TDX JSON/HTML boards offline. Pure Python standard library, no dependencies.*

## 資料來源與誠實降級

- 即時誤點的公開來源是交通部 **TDX** 平臺（台鐵即時誤點與車站資訊由 TDX 提供），使用需自行註冊並申請 API 金鑰（Client ID / Secret）：<https://tdx.transportdata.tw/>
- **沒有金鑰、或抓取失敗時，本工具不會編造誤點**：它會說明無法取得即時資料、附上官方查詢連結（臺鐵官網 <https://www.railway.gov.tw/>），並以結束碼 2 退出。
- 開發時無 TDX 金鑰可用，因此即時抓取路徑未做線上驗證；解析邏輯以離線 fixture（TDX JSON 格式與 HTML 看板）做 unittest 驗證。欄位缺漏時顯示「誤點資料缺漏」，不推測。
- 車站代碼僅內建已查證的臺北站（1000）；其他車站請查 TDX 車站資料後以 `--station-id` 指定，本工具不猜代碼。

## 使用範例

```bash
# 設定 TDX 金鑰（自行申請，勿寫進程式碼或提交到版控）
export TDX_CLIENT_ID=你的ClientID
export TDX_CLIENT_SECRET=你的ClientSecret

# 查臺北站即時看板；只看誤點 5 分鐘以上／特定車次
python3 tw_tra_delay.py board --station 臺北
python3 tw_tra_delay.py board --station-id 1000 --min-delay 5
python3 tw_tra_delay.py board --station 臺北 --train 123

# 離線解析已存下的看板檔（不需金鑰、不連網）
python3 tw_tra_delay.py board --file tests/fixtures/liveboard.json --min-delay 5
python3 tw_tra_delay.py board --file tests/fixtures/board.html

# 官方查詢連結
python3 tw_tra_delay.py links
```

無金鑰直接執行 `board` 會誠實降級：印出無法取得即時資料的原因與官方連結，結束碼 2。

## 測試

```bash
python3 -m unittest discover -s tests -v
```

離線測試（fixture 解析、篩選、無金鑰降級），不連網。

## 授權

MIT，見 [LICENSE](LICENSE)。
