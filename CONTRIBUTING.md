# 貢獻指南 Contributing

感謝你想讓 tw-toolbox 更好！本 repo 是台灣生活小工具（`tools/`）與 AI skill（`skills/`）的合集，工具皆為 Python 標準函式庫 CLI、skill 皆為 `SKILL.md` 文件。以下說明如何回報問題、提出建議與送出修改。

## 回報問題與提出建議

- 先搜尋既有 issue，確認沒有重複的問題或建議。
- 開新 issue 時請使用內建模板：[bug 回報](.github/ISSUE_TEMPLATE/bug_report.md) 或[功能建議](.github/ISSUE_TEMPLATE/feature_request.md)，並盡量填齊欄位。
- 回報 bug 時請附上實際執行的指令與終端機輸出原文，以及作業系統與 Python 版本；貼上前請移除個人資料、API 金鑰與帳號等敏感資訊。
- 若問題與資料正確性有關（假日、發票中獎號碼、信用卡回饋、台鐵誤點等），請附官方或公開資料來源連結，方便核對。

## 開發環境

- 需要 Python 3.10 以上（各工具 `pyproject.toml` 的 `requires-python`；`tw-invoice-checker` 為 3.9 以上）。
- 工具只用 Python 標準函式庫，不需安裝相依套件，clone 後即可直接執行：

```bash
git clone https://github.com/zenyi0910/tw-toolbox.git
cd tw-toolbox
python3 tools/tw-holiday/tw_holiday.py check 2026-02-20
```

## Repo 結構

```text
tools/    各工具一個子目錄：主程式 .py、README.md、LICENSE、tests/，部分含 data/ 與 pyproject.toml
skills/   tw-life/（台灣生活）與 muse/（Muse 實用）兩包 skill，每個 skill 一個子目錄含 SKILL.md
```

## 如何貢獻

1. **Fork 本 repo**，從最新主分支開一個新分支，分支名建議簡述用途，例如 `fix/tw-holiday-next`、`feat/tw-tra-delay-station`、`docs/readme-example`。
2. **一次 PR 做一件事**：修一個 bug、加一個功能或改一份文件，避免混雜不相關修改，方便 review。
3. **修改工具時**：
   - 維持「只用 Python 標準函式庫、不需安裝相依套件」的原則；若真的需要第三方套件，請先開 issue 討論。
   - 新功能或 bug 修復請一併新增或更新 `tests/` 內的 unittest，測試應可離線執行（網路相關邏輯請用 fixture 或 mock，不要讓測試真的連外）。
   - 若行為或指令有變，同步更新該工具的 `README.md`；範例輸出請實際執行後貼上原文，不要憑空編寫。
   - 資料檔（例如 `data/holidays.json`、`data/cards.json`）更新時，請在 PR 說明資料來源、查詢日期與適用期間；範例資料須明確標示為範例，不得冒充官方公告。
   - 不得把 API 金鑰、帳號密碼或個人資料寫進程式碼、測試或文件；需要金鑰的功能請比照 `tw-tra-delay`，由使用者以環境變數提供，無金鑰時誠實降級並附官方連結，不編造資料。
4. **新增工具時**：在 `tools/` 下建立子目錄，至少包含主程式、繁體中文 `README.md`（說明用途、資料來源、使用範例、測試方式）、`LICENSE`（MIT）與 `tests/`，並在根目錄 `README.md` 的工具表加上一列。
5. **修改或新增 skill 時**：每個 skill 為一個子目錄，內含 `SKILL.md`，開頭 YAML frontmatter 需有 `name` 與 `description`（`description` 說明何時該使用這個 skill），正文以繁體中文撰寫，並同步更新所屬 skill 包的 `README.md` 一覽表。內容不得包含個人資料。
6. **文件與截圖**：文件以繁體中文為主（可附英文摘要）。截圖請放 `docs/images/`，檔名用工具名加情境（例如 `tw-holiday-check.png`），引用時附替代文字，且畫面不得含敏感資訊；文字範例輸出仍為主要說明，截圖僅作輔助。

## 測試方式

每個工具的測試都在其子目錄的 `tests/`，使用 Python 內建 `unittest`，離線可跑、不需連網。在 repo 根目錄執行全部工具的測試：

```bash
for d in tools/*/; do
  echo "== $d"
  (cd "$d" && python3 -m unittest discover -s tests -v)
done
```

或只跑單一工具（以 `tw-holiday` 為例）：

```bash
cd tools/tw-holiday
python3 -m unittest discover -s tests -v
```

送出 PR 前請確認：

- 你修改到的工具測試全部通過（輸出 `OK`）。
- 若改到共用文件或根目錄 `README.md`，連結與範例指令實際執行無誤。
- 新增的範例輸出為實際執行結果，且註明執行日期與資料性質（例如範例資料、離線 fixture）。

## 送出 Pull Request

- PR 標題簡述做了什麼，例如 `fix(tw-holiday): 修正 next 跨年連假計算`。
- PR 說明請包含：修改動機、改了哪些檔案、如何測試（貼上測試指令與結果）、資料來源（如有）。
- 若 PR 對應某個 issue，請在說明中引用（例如 `Closes #12`）。
- 送出後請留意 review 意見；需要調整時直接在同一分支追加 commit 即可。

## 授權

送出貢獻即表示你同意你的貢獻以本 repo 的 [MIT 授權](LICENSE) 發布。
