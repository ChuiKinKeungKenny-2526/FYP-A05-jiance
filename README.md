# FYP-A05 檢測

呢個倉庫而家仍然放住 FYP-A05 **官方記憶同架構審查約定**。要跟：官方記憶之後住喺產品倉固定前綴資料夾 `jiance檢測倉/`，唔散入 `docs/`，亦唔堆在產品倉根目錄。搬遷尚未開始。而家仍然讀本倉。產品倉該資料夾而家只係過時副本，唔好而家改讀。

公開網址（而家嘅官方記憶；搬遷完成後留作歷史倉）：https://github.com/ChuiKinKeungKenny-2526/FYP-A05-jiance

- 產品倉（App、雲端程式、Terraform；搬遷完成後官方記憶住喺 `jiance檢測倉/`）：[https://github.com/ChuiKinKeungKenny-2526/FYP-A05](https://github.com/ChuiKinKeungKenny-2526/FYP-A05)
- 而家本倉仍然保存已拍板認知、現況板、已知案例、決策紀錄，同雲端第一線要遵守嘅 Harness。搬遷完成後，呢啲官方記憶檔改住產品倉 `jiance檢測倉/`；舊檢測倉留低，唔刪、唔封存，之後唔再當官方記憶來源
- 本倉**唔係**產品 App，亦**唔會**、**唔可以**寫入產品所用嘅 Google Cloud 專案
- 同學唔使登入都可以讀呢個公開倉庫
- 三道閘仍然分開：入產品 `main`（產品功能／應用程式碼）、更新官方記憶、official apply。產品功能 pull request 唔可以順便改 `jiance檢測倉/`。而家尚未搬遷，亦尚未改分支保護或 CODEOWNERS。Firestore 仍然唔做第二真相，唔可以蓋過 Git

產品細節以產品倉官方文件為準，尤其是 [`docs/UNIFIED_BASELINE.md`](https://github.com/ChuiKinKeungKenny-2526/FYP-A05/blob/main/docs/UNIFIED_BASELINE.md)、[`docs/OFFICIAL_STATUS.md`](https://github.com/ChuiKinKeungKenny-2526/FYP-A05/blob/main/docs/OFFICIAL_STATUS.md)、[`docs/CICD_DESIGN.md`](https://github.com/ChuiKinKeungKenny-2526/FYP-A05/blob/main/docs/CICD_DESIGN.md) 同 [README](https://github.com/ChuiKinKeungKenny-2526/FYP-A05/blob/main/README.md)。本倉唔另建第二份產品基線，亦唔複製產品倉全文。對齊產品官方 `main` 至 2026-12-01 19:56（香港時間）`57bc16244555561ba8ebf19d644b3094cd05778c`（產品 PR #30）。即時修訂名、digest、流量百分比唔寫喺本倉。快樂路徑同 2026-11-30 歷史 apply 見 [`MASTER_DESIGN.md`](MASTER_DESIGN.md)。

## 點用精煉包

做任何查詢、可行性判斷、改動建議或審查之前：

1. 打開本倉嘅 [`PACK.md`](PACK.md)，把**成份短地圖**丟俾你用緊嘅編程 AI。
2. 確認精煉包版本仍然係 [`PACK.md`](PACK.md) 開頭寫明嗰個；若過期，先更新再繼續。
3. 按短地圖指示，再打開你今次用得着嘅正文（至少要睇 [`CURRENT_STATUS.md`](CURRENT_STATUS.md)）。
4. 詳細設計、已知案例、已駁回決定，用到先至打開，唔好假設舊對話已經係最新官方記憶。

精煉包係目錄加硬規則，唔係把全部官方設計一次倒進去。

## 文件

| 檔案 | 用途 |
|---|---|
| [`PACK.md`](PACK.md) | 精煉包：短地圖、現行版本、硬規則 |
| [`MASTER_DESIGN.md`](MASTER_DESIGN.md) | 已拍板設計；清楚標明「已設計但未實作」 |
| [`EDGE_CASES.md`](EDGE_CASES.md) | 已知事件同邊緣案例，包括密鑰抹除類 |
| [`CURRENT_STATUS.md`](CURRENT_STATUS.md) | 現況板：最新狀態（待確認、Demo 暫用、已知差距；已入 main 或已上雲但記憶未對齊） |
| [`DECISIONS.md`](DECISIONS.md) | 可搜尋決策紀錄（已拍板、已駁回、已取代） |
| [`HARNESS.md`](HARNESS.md) | 審查同確認手續：程式閘口 vs AI 判斷 |
| [`DISCORD_USAGE.md`](DISCORD_USAGE.md) | Discord 用法（伺服器、論壇、五個標籤已有；#檢查通知同 #待確認通知已經存在並在用） |
| [`scripts/check_memory_schema.py`](scripts/check_memory_schema.py) | 唔經模型嘅格式檢查 |
| [`CODEOWNERS`](CODEOWNERS) | 已拍板文件嘅審查名單 |

## 檢查官方記憶格式

唔經語言模型。核對編號、分類、必填欄位、連結，同回覆引用索引係咪齊：

```sh
python3 scripts/check_memory_schema.py
```

可選：`python3 scripts/check_memory_schema.py --root .`  
成功完結碼係 0；有錯會列出檔案同項目編號。

而家喺本檢測倉倉庫根目錄跑上面嗰句。搬遷完成後，改喺產品倉 `jiance檢測倉/` 資料夾跑同一句 `python3 scripts/check_memory_schema.py`（該資料夾就係搬遷後嘅官方記憶根目錄）。搬遷尚未開始，而家唔好對住產品倉過時副本跑。

## 而家仲未做嘅

以下已經設計，但**尚未建成**，唔好當成已經上線：

- 自動 @、夜間品質審查、第一線重調未上線。自動開 Discord「解釋檢查失敗」帖仍然停、未做。同學尚未獲通知開始使用
- 指定確認人嘅「收集／確認」動作面
- 官方記憶搬入產品倉 `jiance檢測倉/` 尚未開始。產品倉該資料夾而家只係過時副本，唔好而家改讀。分支保護、CODEOWNERS、路徑限制喺搬遷時先落地。見 DEC-001

以下**已經落地**，唔好再寫成未做：

- 真正產品 PR 的審查主場已經係 GitHub 留言（產品 PR #44，已合併並部署到 Project B）。第一線已經唔會再自動開 Discord「請審查、準備入 main」。Discord 只用嚟討論。五個用法標籤仍然在，包括人手用「請審查、準備入 main」開討論帖。Discord 人手用法「解釋檢查失敗」仍然保留；唔會自動開呢類解釋帖。`#檢查通知` 仍然唔會自動貼 CI 結果。
- 產品倉 `.github/workflows/ci-failure-note.yml`（工作流程名「檢查失敗留言」；產品 PR #46）會喺名為 `CI` 的工作流程完結之後，由 `main` 跑。只會喺對住產品 `main`、而且必需要求檢查名剛好係 `ci` 失敗時，喺嗰張產品 pull request 留一則去重留言。`high-risk` 同 `ai-explain`（包括「需要長評」「普通高風險」）唔會因此留呢則留言。呢個工作流程本身唔係必需要求檢查，唔改合併掣；留言寫唔到亦唔會令 `ci` 失敗。呢條路徑冇用 Vertex／模型。
- 產品倉獨立高風險檢查 `high-risk`，同獨立檢查 `ai-explain`，已經接到產品 `main` 合併掣，同 `ci` 一齊強制（2026-12-05 再核對）。
- 產品倉 CI 路徑，同官方 `apply.yml` 加 GitHub Environment `gcp-apply`，已經喺產品 `main`。正式 apply 只可以由 `main` 以 `workflow_dispatch` 觸發，要輸入 `APPLY`，並經 `gcp-apply` 批准。IDE：`bash scripts/dispatch-official-apply.sh`（產品 PR #33），仍然要先喺 `Confirmation:` 打準 `APPLY` 先會 dispatch。之後，若已登入嘅 `gh` 帳號係已列名嘅 `gcp-apply` User reviewer，腳本可以只自動批准呢一次剛 dispatch 的 run；若自動批准失敗或呢個登入唔在名單，仍然要人手喺該 run 批准 `gcp-apply`。GUI：apply.yml 頁 Run workflow，`confirm` 仍然要打準 `APPLY`，再批准 `gcp-apply`。本地 `terraform apply` 唔係官方。Dispatch 本身唔係 terraform apply。把程式推上 GitHub **仍然唔會**自動 apply。換映像嘅快樂路徑係一張 pin-only pull request 加一次 apply：等到 Ready 先切 100% 同現有 0% `cand`，記錄 pull request 唔好再 apply。唔好再把兩次人手 apply 寫成現行設計。見 [`MASTER_DESIGN.md`](MASTER_DESIGN.md)、[`HARNESS.md`](HARNESS.md) 第 10 節，同產品倉 [`docs/CICD_DESIGN.md`](https://github.com/ChuiKinKeungKenny-2526/FYP-A05/blob/main/docs/CICD_DESIGN.md)。
- 產品倉 `main` 要追上最新先可以合併。指定確認人於 2026-12-01 親眼確認 Settings「Require branches to be up to date before merging」已經開啟；本倉冇用 API 核對 `strict`。落後 `main` 就唔好另開 pull request。見 [`HARNESS.md`](HARNESS.md) 第 9 節。呢項唔守護官方 apply。
- 本倉 `main` 經典分支保護已經由本倉擁有者開啟（2026-11-29 約 21:52 香港時間），並於 2026-11-30 調整審查要求。必須經 pull request 先入 `main`；`required_approving_review_count` 係 0（唔要求 GitHub 批准審查）、唔要求 CODEOWNERS 審查、陳舊審查會作廢、管理員都要守規則；冇必需要求嘅狀態檢查（本倉冇 Actions workflow，格式檢查仍然本地跑 `python3 scripts/check_memory_schema.py`）；唔准強推、唔准刪分支。官方記憶只可以由指定確認人自己改檔、開自己嘅 PR。例外：第一線可以開或更新只改現況板「待確認」嘅 PR；唔可以改已拍板正文，唔可以自行合併或確認。「合 PR #N」仍然只可以由指定確認人使用，包括呢啲 PR。同學唔可以開檢測倉官方記憶 PR。見 [`HARNESS.md`](HARNESS.md) 第 4、7 節。
- 現況板「待確認」窄路已經上線（2026-12-06）：監測／第一線機械人可以喺符合條件時，開或更新一張檢測倉 pull request，只改 `CURRENT_STATUS.md` 嘅「待確認」節（`PEND-###`）；唔可以推送或合併本倉 `main`，唔可以改已拍板正文，亦唔可以改現況板其他節。狀態欄寫入尚未上線。呢啲 PR 仍然要由指定確認人合併；第一線唔可以自行合併或確認。同學同同學編程 AI 唔可以改呢份板。
- 獨立審查專案（Project B）`fyp-a05-jiance-review`（地區 `asia-east2`，帳單已連結）已經開立。第一線 Cloud Run 服務 `parking-review-bot` 正在運行：讀本倉同公開產品倉嘅官方 Git；唔可以確認，唔可以寫已拍板正文，亦唔寫入產品 App 雲端 `total-velocity-507606-q2`。第一線已經唔會再自動開 Discord「請審查、準備入 main」。真正產品 PR 的審查主場係 GitHub 留言；Discord 只用嚟討論。
- Discord 伺服器「泊車副駕 官方」已經存在。論壇同五個用法標籤已有，第一線已經接上，可以回覆呢五種用法。#檢查通知同只有確認人可睇嘅 #待確認通知已經存在並在用。

產品倉把程式推上 GitHub **唔會**自動改產品雲端。本倉亦唔會加入產品用嘅 `apply.yml`，亦唔會對產品雲端做 `terraform apply`。本倉唔加 GitHub Actions workflow，亦唔改產品倉分支保護。

## 安全

唔好把密鑰、服務帳戶金鑰、`terraform.tfvars`、API 真值或任何秘密寫入本倉。需要引用產品雲端時，只寫已經公開出現喺產品倉官方文件嘅名稱（例如專案編號、地區、映像庫名），唔好寫入現行密鑰、密碼或未核實嘅即時釘值。
