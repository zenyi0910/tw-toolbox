# 台灣生活 Skill 包（tw-life-skills）

覺得好用，歡迎到 GitHub 點個 star ⭐ https://github.com/zenyi0910/tw-toolbox

給 AI agent 使用的台灣生活情境 skill 集合。每個 skill 是一個子目錄，內含一份 `SKILL.md`（YAML frontmatter：`name`、`description`），以繁體中文撰寫，整理自實際使用經驗：信用卡活動登錄、通路回饋查詢、台鐵誤點分析、統一發票對獎。

## Skills 一覽

| Skill | 用途 |
| --- | --- |
| [esun-campaign-registration](esun-campaign-registration/SKILL.md) | 玉山信用卡活動登錄：準時登錄、單一排程跑全部活動避免核准卡綁定問題、佇列檔管理、開搶前預載、結果回寫、失敗全盤分析 |
| [credit-card-channel-cashback](credit-card-channel-cashback/SKILL.md) | 信用卡通路回饋查詢：回答哪張卡、綁哪個支付、幾趴、要不要登錄、額滿沒；每次即時查證，偏好固定通路／無腦回饋 |
| [tra-delay-analysis](tra-delay-analysis/SKILL.md) | 台鐵誤點分析：查使用者當天方向與上游 2 小時內到站班次、不只看官方「運行正常」、查事故路段新聞、絕不編造原因 |
| [tw-invoice-check](tw-invoice-check/SKILL.md) | 統一發票對獎：抓財政部中獎號碼、末三碼快速對獎、雲端發票專屬獎說明 |

## 安裝方式

把需要的 skill 子目錄複製到你的 agent 的 skills 目錄即可，例如：

```bash
# 複製全部
cp -r esun-campaign-registration credit-card-channel-cashback \
      tra-delay-analysis tw-invoice-check \
      <你的 skills 目錄>/

# 或只複製單一 skill
cp -r tw-invoice-check <你的 skills 目錄>/
```

複製後重新啟動或重新載入 agent，skill 會依 `SKILL.md` frontmatter 的 `description` 在適當情境被觸發。

## 使用注意

- 本專案不含任何個人資料、帳號或地址；涉及身分證、生日、卡號等資料時，一律由使用者自行提供，並透過安全機制處理，不要寫入 skill 或佇列檔。
- 回饋率、活動名額、中獎號碼、誤點資訊等時效性資料，skill 要求每次即時查證官方來源，不憑舊資料回答。

## 授權

MIT License，見 [LICENSE](LICENSE)。
