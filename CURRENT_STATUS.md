# 現況板

呢份係可搜尋嘅現況清單，以本 Git 檔為準。Discord 只負責討論同通知，唔代替呢份板。

每次做查詢、可行性、建議或審查之前，都要先讀呢份板。精煉包版本見 [`PACK.md`](PACK.md)。

## 編號同欄位

編號全倉唯一，前綴代表分類：

| 前綴 | 分類 |
|---|---|
| `PEND-###` | 待確認 |
| `ALIGN-###` | 代碼已入、記憶未確認 |
| `DEMO-###` | Demo 暫用 |
| `TRIAL-###` | 試行中 |
| `GAP-###` | 已知差距 |
| `Q-###` | 開放問題 |
| `IDEA-###` | 理想／未做 |

每個項目必填：`id`、`category`、`who`、`what`、`area`、`links`、`revision`。`until_when` 喺「Demo 暫用」為必填（用到幾時）；其他分類可寫 `null`。內容改過就要把 `revision` 遞增（v1、v2、v3…）；完整建議指紋由手續系統保存，板上用短版本號。

`area` 只可以用以下 13 個值：攝取、資料生命週期、Artifact Registry、Cloud Run、API、App、CI/CD、官方記憶、審查流程、Discord、密鑰、Terraform、其他。

已駁回項目唔長期放喺呢份板，改入 [`DECISIONS.md`](DECISIONS.md)。若駁回後仲有代碼要改返，用 `ALIGN-###`，並設 `revert_remaining: true`（可選填 `related_decision` 指向相關決策編號）。冇「待辦」呢個分類。

Demo 同 ALIGN 唔好混用：已入產品 `main`、而且係 Demo 暫用嘅，只記作 `DEMO-###`（必須有 `until_when`）。`ALIGN-###` 只用於已經入產品 `main`、但已拍板官方記憶尚未對齊嘅代碼。若同一張產品 PR 同時留下呢兩類工作，要分開記成兩項，唔好用 ALIGN 代替 DEMO，亦唔好用 DEMO 代替 ALIGN。純測試，或細改動而且已經完全對齊，唔使開 `ALIGN-###`。Demo 暫用過期後，收集時必須再出現。

機械人日後只可以更新待確認同狀態欄，唔可以改已拍板正文。

## 待確認

目前空白。尚未有已提交、等指定確認人處理嘅建議。

## 代碼已入、記憶未確認

目前空白。若代碼已入產品 `main`，但已拍板官方記憶尚未對齊，必須喺呢度用 `ALIGN-###` 列出，唔可以無聲消失。純測試，或已經完全對齊嘅細改動，唔使列。已入產品 `main` 嘅 Demo 暫用，記喺下一節，唔用 ALIGN。

## Demo 暫用

目前空白。新增項目時必須寫 `until_when`（用到幾時），並說明唔觸及正式雲端。若該 Demo 已入產品 `main`，仍然只記喺呢一節，唔改用 ALIGN。

## 試行中

目前空白。

## 已知差距

以下項目來自產品倉官方文件，或已記錄喺審查設計入面嘅已知事件類型。本板**唔寫**未核實嘅即時釘值、現況度量或修訂名稱，亦唔複製正式服務映像 digest。

擷取排程同 `raw/` 生命週期已經按產品官方文件落地，唔再列喺呢度。見 [`EDGE_CASES.md`](EDGE_CASES.md)、[產品倉 `docs/UNIFIED_BASELINE.md`](https://github.com/ChuiKinKeungKenny-2526/FYP-A05/blob/main/docs/UNIFIED_BASELINE.md) 同 [產品倉 `docs/OFFICIAL_STATUS.md`](https://github.com/ChuiKinKeungKenny-2526/FYP-A05/blob/main/docs/OFFICIAL_STATUS.md)。

### GAP-003 正式服務映像尚未回到 Artifact Registry hkparking

```memory-item
id: GAP-003
category: 已知差距
who: 產品倉官方文件
what: 正式服務映像仍然未回到 Artifact Registry hkparking。未將該映像重新放入之前，計劃唔好改服務映像、流量修訂，或為換密鑰而改 backend_secret_reload_ts，否則會嘗試開新修訂並失敗。呢個同映像庫重建後、正式所用映像尚未回到庫中屬同一類已知風險。本板唔複製該 digest。唔好叫人重建映像庫。2026-11-29 對齊產品官方 main 時，呢項仍然係差距；文件 PR #22 合併之後冇官方 apply，亦冇因此把映像補返入庫。
area: Artifact Registry
until_when: null
links:
  - https://github.com/ChuiKinKeungKenny-2526/FYP-A05/blob/main/docs/CICD_DESIGN.md
  - https://github.com/ChuiKinKeungKenny-2526/FYP-A05/blob/main/docs/OFFICIAL_STATUS.md
  - EDGE_CASES.md
revision: v2
```

### GAP-004 有 Cloud Run 修訂曾處於 Ready=False

```memory-item
id: GAP-004
category: 已知差距
who: 審查設計紀錄
what: 已知有正式 Cloud Run 修訂曾經處於 Ready=False。唔好把「服務而家似行緊」等同所有修訂都健康。本板唔寫修訂名稱，亦唔宣稱而家係唔係仍然非 Ready（即時值未喺本倉核實）。處理或宣布已修復必須走待確認，而且唔好叫人重試 gcloud run services update。
area: Cloud Run
until_when: null
links:
  - EDGE_CASES.md
revision: v1
```

## 開放問題

### Q-001 邊啲原文欄其實唔使留

```memory-item
id: Q-001
category: 開放問題
who: 產品倉官方文件
what: 邊啲擷取原文欄其實唔使留，仍待之後研究。產品倉統一時冇改檔案格式。2026-11-29 產品官方文件仍然寫明未確認。呢項尚未拍板，唔好當已決定可以刪欄。
area: 攝取
until_when: null
links:
  - https://github.com/ChuiKinKeungKenny-2526/FYP-A05/blob/main/docs/UNIFIED_BASELINE.md
  - https://github.com/ChuiKinKeungKenny-2526/FYP-A05/blob/main/docs/OFFICIAL_STATUS.md
revision: v2
```

## 理想／未做

下列係已拍板方向、但尚未建成嘅工作。唔好當成已經上線。產品倉 CI／官方 apply 路徑，同本倉 `main` 分支保護，已經落地，唔再列喺呢度。見 [`HARNESS.md`](HARNESS.md) 同 [`MASTER_DESIGN.md`](MASTER_DESIGN.md)。

### IDEA-001 Discord 討論入口

```memory-item
id: IDEA-001
category: 理想／未做
who: 設計確認
what: 以一個論壇為同學主入口，另加說明頻道、檢查通知、同只有確認人可睇嘅待確認通知。開帖必選五個用法標籤之一。詳見 DISCORD_USAGE.md。已設計，尚未建成。
area: Discord
until_when: null
links:
  - DISCORD_USAGE.md
  - MASTER_DESIGN.md
  - DEC-007
revision: v1
```

### IDEA-002 獨立雲端審查專案（Project B）同第一線 AI

```memory-item
id: IDEA-002
category: 理想／未做
who: 設計確認
what: 稍後由指定確認人另行開立獨立雲端專案，運行第一線審查 AI。只審查產品同維護本倉手續，唔寫入產品 App 雲端。尚未開立，亦尚未充值。
area: 審查流程
until_when: null
links:
  - MASTER_DESIGN.md
  - DEC-004
  - DEC-009
revision: v1
```

### IDEA-003 收集同確認動作面

```memory-item
id: IDEA-003
category: 理想／未做
who: 設計確認
what: 指定確認人用「收集」取出待確認隊列，一次只處理一項，撳確認或駁回。確認只有兩個邏輯入口，共用允許名單、審計同建議版本指紋：（甲）顧問對話入面嘅「收集」流程；（乙）只有擁有者可用嘅後備動作面（可用私人頻道掣或細確認頁來實作，兩者係同一後備入口嘅實作選擇，唔係第三個入口）。顧問唔係必要閘口。已設計，尚未建成。
area: 審查流程
until_when: null
links:
  - HARNESS.md
  - MASTER_DESIGN.md
  - DEC-005
revision: v2
```
