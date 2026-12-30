# tw-invoice-checker — 台灣統一發票對獎 CLI

覺得好用，歡迎到 GitHub 點個 star ⭐ https://github.com/zenyi0910/tw-toolbox

輸入發票號碼（完整 8 碼或末三碼），自動抓財政部稅務入口網公布的最新一期中獎號碼並比對中獎金額。純 Python 標準函式庫，無第三方依賴。

A small CLI that checks Taiwan uniform invoice （統一發票） numbers against the latest winning numbers published by Taiwan's Ministry of Finance. Pure Python standard library, no third-party dependencies.

## 功能 Features

- 完整 8 碼比對：特別獎（1,000 萬）到六獎（200 元）
- 末三碼快速對獎：先確認是否至少中六獎，再輸入完整號碼
- 自動忽略字軌英文與分隔符號（如 `AB-12345678`）
- 中獎號碼來源：[財政部稅務入口網](https://www.etax.nat.gov.tw/etwmain/etw183w) 公開頁面

注意：本工具只比對一般獎項（特別獎～六獎），不含雲端發票專屬獎；對獎結果僅供參考，領獎資格以財政部公告為準。

Note: checks the regular prizes only (Special through Sixth), not the cloud-invoice exclusive prizes. Results are for reference; the Ministry of Finance announcement is authoritative.

## 安裝 Installation

需要 Python 3.9 以上。直接下載 `tw_invoice_checker.py` 即可，不需安裝套件。

Requires Python 3.9+. Just download `tw_invoice_checker.py`; nothing to install.

```bash
git clone https://github.com/zenyi0910/tw-invoice-checker.git
cd tw-invoice-checker
```

## 使用 Usage

```bash
# 只看本期中獎號碼
python3 tw_invoice_checker.py --numbers

# 完整號碼對獎（可一次多張）
python3 tw_invoice_checker.py 28745017 AB-12345678

# 末三碼快速對獎
python3 tw_invoice_checker.py 017 999
```

範例輸出 Example output:

```
期別 Period: 115年9-10月
特別獎 Special: 97606522
特獎 Grand: 76160702
頭獎 First: 02096005, 28745017, 76740352

28745017: 頭獎 First Prize NT$200,000 (matched last 8 digits of 28745017)
末三碼 999: 未中獎 (no prize)
```

## 測試 Tests

離線可跑，不需網路：

```bash
python3 -m unittest discover -s tests -v
# 或 pytest tests/
```

## 資料來源 Data source

中獎號碼來自財政部稅務入口網統一發票中獎號碼頁面：https://www.etax.nat.gov.tw/etwmain/etw183w
每期開獎日為單月 25 日，頁面公布最新一期號碼。若財政部改版導致解析失敗，程式會提示改至官網確認。

## License

[MIT](LICENSE)
