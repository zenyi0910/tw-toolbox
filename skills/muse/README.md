# Muse 實用 Skill 包

覺得好用，歡迎到 GitHub 點個 star ⭐ https://github.com/zenyi0910/tw-toolbox

四個經過實際使用驗證的 Muse skill，整理成可直接安裝的 `SKILL.md`。
內容是通用的工作方法，不含任何個人資料。

每個 skill 是一個子目錄，內含一份 `SKILL.md`：
檔案開頭的 frontmatter 有 `name` 與 `description`
（`description` 內含何時該使用這個 skill），
正文以繁體中文撰寫原則、做法、驗收檢查與常見錯誤。

## Skills 一覽

| Skill | 用途 | 何時使用 |
| --- | --- | --- |
| [`schedule-script-gate`](schedule-script-gate/SKILL.md) | 排程改腳本 gate 省用量 | 建立或優化重複執行的 cron 排程、輪詢檢查、定期監控，且多數執行無事可做時；也用於判斷該用 hook 事件觸發取代輪詢 cron 的情況 |
| [`opening-time-runbook`](opening-time-runbook/SKILL.md) | 搶票／登錄／訂位準時流程 | 任務有明確開放時刻且名額有限（售票、活動登錄、熱門訂位、限量申辦）時；需要使用者接手付款的任務絕不用排程執行 |
| [`third-party-skill-evaluation`](third-party-skill-evaluation/SKILL.md) | 第三方 skill 候選完整評估 | 使用者分享或要求安裝外部 skill／技能包，或要從搜尋結果挑選候選時；安裝前查版本、依賴、硬體、API key 與付費、可用比例，不適合就不列 |
| [`tappable-confirmations`](tappable-confirmations/SKILL.md) | 確認用可點選項 | 需要使用者做決定、確認風險、選擇方案或核准下一步時；一次一個決策，結論先行，不叫使用者打確認句 |

### 各 skill 重點

- **schedule-script-gate**：重複排程先跑便宜的確定性腳本檢查，
  無事靜默結束（不開瀏覽器、不讀長規則、不通知）；
  gate 出錯時 fail-open，寧可多做不可漏做；
  來源有事件機制時優先用 hook 取代輪詢。
- **opening-time-runbook**：提前預載頁面與登入、確認開搶時間、
  預先決定首選／備選／底線；需要使用者接手付款或輸入敏感資料的任務
  絕不用排程執行，排程只做提醒；失敗後做全盤時間軸分析並寫回改進。
- **third-party-skill-evaluation**：列出候選前逐項查證版本、依賴、
  硬體、API key／付費、可用比例與既有功能重疊，不適合就不列；
  風險確認後才安裝，安裝後用真實輸入做驗收測試。
- **tappable-confirmations**：需要確認時給可點選項，
  選項寫成使用者會說的話，一次只問一個決策；
  沒有可點選項工具時，退而讓使用者回一個數字。

## 安裝方式

### 方式一：複製到 custom skills 目錄（建議）

把想要的 skill 子目錄複製到 Muse 的自訂 skill 目錄：

```bash
# 在本專案根目錄執行；<skill-name> 換成要安裝的 skill 名稱
cp -r <skill-name> ~/workspace/custom-skills/

# 或一次安裝全部四個
cp -r schedule-script-gate opening-time-runbook \
      third-party-skill-evaluation tappable-confirmations \
      ~/workspace/custom-skills/
```

安裝後開啟新對話，skill 會依 `description` 描述的情境被選用；
也可以在對話中直接指名使用，例如「用 opening-time-runbook 準備這次搶票」。

### 方式二：只取單一檔案

每個 skill 都是自包含的單一 `SKILL.md`，沒有相依檔案。
若你的環境使用不同的 skill 目錄，把對應子目錄（或其中的 `SKILL.md`）
放到該環境的 skill 路徑即可，目錄名稱與 frontmatter 的 `name` 保持一致。

### 驗證安裝

1. 確認 `~/workspace/custom-skills/<skill-name>/SKILL.md` 存在。
2. 確認檔案開頭 frontmatter 可解析，且含 `name` 與 `description`。
3. 開新對話，給一個符合該 skill `description` 的任務，
   確認 agent 依 skill 內容執行（或直接指名 skill 測試）。

## 客製化

這些 skill 是方法論，不是硬性規則。建議依自己的環境調整：

- 把範例中的工具、路徑換成你實際使用的。
- 把團隊或個人的底線（例如價格上限、通知偏好）補進對應段落。
- 每次任務失敗覆盤後，把改進寫回 skill，讓它越用越準。

## 授權

MIT，見 [LICENSE](LICENSE)。
