# FACTS — 第 1 集｜一個雲端產品，實際由什麼組成？

Every claim the narration or the screen makes, with its basis. "Illustrative" = a teaching
simplification about the fictional Vortex 茶鋪, not a measurement or a vendor fact.

| # | Claim (scene) | Basis | Status |
|---|---|---|---|
| 1 | 前端是使用者看得到、操作得到的部分，跑在使用者的手機或瀏覽器 (S03) | Client–server model; reference package M01-S04 (F-series sources in `04_references/`) | Standard |
| 2 | 後端處理業務規則：價格、營業狀態、庫存 (S04) | Reference M01-S04; general practice | Standard; the three checks are illustrative |
| 3 | 後端不直接相信前端送來的資料，會自己重算價錢 (S04) | Server-side validation: OWASP Input Validation Cheat Sheet ("input validation must be implemented on the server-side") | Standard practice, stated as what a well-built backend does |
| 4 | 後端跑在遠端的電腦上 (S04) | Client–server model | Standard |
| 5 | 資料庫保存並可查詢結構化紀錄；訂單記在伺服器端，換手機登入仍看得到 (S05) | Reference glossary 資料庫; general practice | Standard; assumes orders are tied to an account |
| 6 | 照片、影片、發票等大檔案通常放在（物件）儲存，資料庫只記位置 (S06) | Common practice with object storage (e.g. Amazon S3 user guide: objects addressed by key/URL) | Standard; "通常" kept on purpose |
| 7 | 雲端是供應商機房裡的電腦，透過網路按需要租用，用多少算多少 (S07) | NIST SP 800-145 (on-demand self-service, resource pooling, measured service); reference M01-S03 | Standard, simplified |
| 8 | 圖上的方塊是分工，不代表機器數量；後端與資料庫可同機，後端也可多份 (S07) | Reference M01-S04 「三個功能方塊不等於三台機器」 | Standard |
| 9 | 下單的六個步驟：送出請求 → 檢查身分與門市 → 查價並計算 → 寫入資料庫 → 回覆 → 更新畫面 (S08) | Typical request path for a create-order operation | Illustrative; payment deliberately left out ("先不管付款") |
| 10 | 「三秒」 (S01, S08) | — | Illustrative number |
| 11 | 照片由前端依後端給的位置直接向儲存取得 (S08) | Common practice (image URLs served from object storage, often via a CDN) | Simplified: the CDN is not mentioned |
| 12 | 照片全灰但可下單 → 多半是儲存那條路；按下送出一直轉圈 → 沿訂單路徑查 (S09) | Follows from 9 and 11 | Illustrative reasoning; "多半" kept on purpose |

| 13 | 網頁前端多半用現成框架；最常聽到 React、Vue、Angular；手機 App 分 iOS 與 Android (S03T) | The three projects' own sites (react.dev, vuejs.org, angular.dev); Stack Overflow Developer Survey (web frameworks) | Standard; "最常聽到" is a general statement, not a ranking |
| 14 | Vortex 有網頁版與手機 App (S03T) | `input/vortex-architecture/` diagram 1: "Browser & App" | From the user's diagram |
| 15 | 雲端廠商最常聽到三家：AWS、Azure、Google Cloud (S07T) | Public market-share reports (e.g. Synergy Research: the three largest providers) | Standard |
| 16 | Vortex 用的是 AWS (S07T) | User instruction 2026-11-14 ("Vortex 因為選擇了 AWS 架構"); both diagrams use AWS services | From the user |
| 17 | 後端常用 Java、Go、Python 來寫；Vortex 的後端全部用 Go (S07T) | General practice; user, 2026-11-14: "our backend all use GO language" | Standard; the Vortex statement is from the user |
| 18 | 負責跑程式的雲端服務統稱運算 (compute) (S07T) | AWS product category "Compute" | Standard |
| 19 | Vortex 的架構圖上有 EKS、ECS、Lambda，都是後端跑的地方 (S07T) | Diagram 1 and 2; summary row 「後端程式執行：原圖列出 EKS／ECS／Lambda」 | Diagram lists them; which workload runs where is unconfirmed and not stated |
| 20 | 資料庫分關聯式與 NoSQL；關聯式像表格，常見 MySQL、PostgreSQL (S07U) | General database taxonomy | Standard, simplified to two families |
| 21 | Aurora 屬於關聯式（相容 MySQL 與 PostgreSQL），在 Vortex 的圖上 (S07U) | Amazon Aurora user guide ("MySQL- and PostgreSQL-compatible relational database"); diagrams 1 and 2 | Standard; what Vortex keeps in Aurora is unconfirmed and not stated |
| 22 | NoSQL 欄位不用先定死、容易擴充；AWS 上最有名的是 DynamoDB (S07U) | Amazon DynamoDB developer guide (serverless NoSQL key-value and document database; only key attributes are fixed) | Standard, simplified; "最有名" is a general statement |
| 23 | Vortex 的使用者、組織和設備資料主要記在 DynamoDB (S07U) | Summary rows 2–4: 「RD 已確認」 | Confirmed by R&D per the user's summary |
| 24 | 儲存空間的正式名稱是物件儲存；AWS 的叫 S3；大檔案多半放這裡 (S07U) | Amazon S3 user guide ("object storage service") | Standard; what Vortex keeps in S3 is not stated |
| 25 | CDN 把檔案先複製到離使用者較近的據點，下載較快；AWS 的 CDN 叫 CloudFront (S09T) | Amazon CloudFront developer guide (edge locations, content served from the nearest edge) | Standard, simplified ("複製" = caching at the edge) |
| 26 | 防火牆把惡意流量擋在外面；Vortex 的圖上這一關叫 WAF (S09T) | AWS WAF developer guide (web application firewall); diagram 1 (Browser & App → WAF) | Standard; diagram shows it |
| 27 | 登入＝身分驗證；Vortex 用的是 Cognito (S09T) | Summary row 1: 「Cognito 負責登入驗證 … RD 已確認」; Amazon Cognito developer guide | Confirmed by R&D per the user's summary |
| 28 | EKS 與 ECS 把程式裝在容器裡執行；Lambda 平常不佔機器，有事件進來才執行一小段程式 (S07T) | Amazon EKS user guide (managed Kubernetes); Amazon ECS developer guide (container orchestration); AWS Lambda developer guide (event-driven, no servers to manage) | Standard, simplified; replaces the earlier "差別後面幾集會講" wording of row 19 |
| 29 | 物件儲存把每個檔案整個當成一個物件，配一個位址（key）存放 (S07U) | Amazon S3 user guide (objects stored in buckets, each identified by a key) | Standard, simplified |
| 30 | 請求 = request；回覆 = response (S09T) | Usage (HTTP request / response) | Standard |
| 31 | WAF 是專門保護網站的防火牆 (S09T) | AWS WAF developer guide ("web application firewall") | Standard |

Terms follow Taiwan usage and the reference glossary: 前端、後端、資料庫、儲存空間（物件儲存）、機房、請求;
added 2026-11-14: 雲端廠商、運算、關聯式資料庫、身分驗證、防火牆.
Vendor names appear only in the 研發術語 scenes (S03T, S07T, S07U, S09T). Not claimed: any price or
performance figure; what each compute service or data store other than DynamoDB does for Vortex.
