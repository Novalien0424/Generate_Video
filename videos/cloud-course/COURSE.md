# 雲端產品是怎麼跑起來的 — 雲端基礎影片課程（課程設計）

Restructured 2026-11-13 from the user's eight-unit outline. The supplied package
(`input/source/cloud_course_package`, "從雲端基礎到 Cloud VMS") is reference material only.

## Focus (user, 2026-11-14) — binding for every unit

- The course's subject is general cloud architecture: how a cloud product is put together and run.
  The eight-unit outline and each unit's teaching stay as designed ("Our original course outline and
  chapters is perfect").
- Vortex is a reference, not the subject. Where a general idea has a name that Vortex R&D uses, the
  course says so in one line ("Vortex 用的是 …"). The Vortex architecture itself is not taught;
  the closing unit applies the eight ideas to it.
- R&D vocabulary is a second goal of every unit: after an idea has been explained in plain words,
  the film gives (1) what R&D calls it, in English where they say it in English, (2) the common
  choices in the industry (for example React, Vue, Angular for a web front end), (3) the matching
  service at Vortex's cloud provider, AWS. Background first, name second, so the name is never the
  first thing the viewer meets.
- Claims about Vortex are limited to what `input/vortex-architecture/` supports and are worded by
  how sure the source is: "Vortex 用的是 …" only for what R&D confirmed (AWS; Cognito for login;
  users, organisations and devices in DynamoDB; the back end is written entirely in Go, user 2026-11-14), otherwise "Vortex 的架構圖上有 …". What each
  compute service runs, which API goes through which entry, and what the other data stores hold are
  unconfirmed and are not stated.
- Form: `研發術語` cutaways (TREATMENT.md) and the term card that fills up through the course. In
  units 1 and 2 they were added between existing scenes without changing those scenes; from unit 3
  on they are written into the script from the start.

### Term map: where each name on the Vortex diagrams is introduced

Every service on the two diagrams gets one home unit, next to the general idea it belongs to.
Units 1 and 2 are built; the rest is the plan for units 3–9 (adjust when each script is written).

| Unit | General terms (English as R&D says it) | Common choices named | Vortex reference (AWS) |
|---|---|---|---|
| 1 | front end, back end, compute, database / DB, relational (SQL) vs NoSQL, object storage, cloud provider, CDN, firewall, authentication | React, Vue, Angular; iOS, Android; Java, Go, Python; MySQL, PostgreSQL; AWS, Azure, Google Cloud | Browser & App; EKS, ECS, Lambda (named only); Aurora; DynamoDB; S3; CloudFront; WAF; Cognito |
| 2 | monolith, microservices, API, REST, JSON, API gateway, load balancer, sync / async, timeout, message queue, pub/sub, stream, serverless | — | API Gateway; ELB; SQS; SNS; SES; Kinesis; Amazon MQ; Lambda (what it is) |
| 3 | image, container, registry, virtual machine | Docker | ECR; ECS (what it is) |
| 4 | service discovery / DNS, configuration, secrets, volume, cache | Docker Compose; Redis / Valkey | Route 53; Parameter Store; Secrets Manager; Valkey; DocumentDB |
| 5 | orchestration, cluster, node, replica, autoscaling | Kubernetes | EKS (what it is) |
| 6 | region, shared responsibility, identity and access (IAM), encryption, certificate, backup | public / private / hybrid | IAM; IAM Identity Center; KMS; Certificate Manager; Network Firewall; AWS Backup |
| 7 | environment, CI/CD, rolling update, rollback | — | Amplify (web front-end hosting and release) |
| 8 | log, metric, alert, audit trail, threat detection | — | CloudWatch; CloudTrail; GuardDuty; Security Hub; Inspector |
| 9 | device connection (IoT), inference, vector search | — | IoT Core; Kinesis (again); Inf2 inference; Bedrock; Zilliz Vector DB; the whole diagram read once |

## What changed from the reference package, and why

| Reference package | This course |
|---|---|
| Every module is told through a video-surveillance customer (青禾連鎖門市: cameras, bandwidth, retention) | Cloud fundamentals taught on a neutral, everyday product. Cloud VMS appears once, as the closing worked example, after all eight units |
| 8 modules, 64 slides, 85–106 min of narration read over static diagrams | 8 short videos + 1 closing video, about 5–6 min each, full motion, one animated demonstration per unit |
| Order: cloud & responsibility → Docker → microservices → Kubernetes → release → reliability → VMS data flows → customer answers | The user's order: what a product is made of → microservices → containers → multi-service apps → Kubernetes → public/on-prem/hybrid → release → operations |
| Tone: careful, heavily qualified ("不代表…", "仍要確認…") | Tone: curious and concrete first, one caveat where it matters. Qualifiers that only matter for surveillance sizing are dropped |
| Each page ends on a verification question for R&D | Kept, as one "問研發的一句話" per video: the audience still has to work with R&D |

Kept from the reference: the audience, the no-code promise, the idea that boxes on a diagram are
roles and not machines, the vocabulary in `02_transcripts/glossary_zh-TW.md` (Taiwan usage), and
the fact discipline (FACTS.md per chapter; sources in `04_references/`).

## Audience and promise

需要和研發協作的 Sales Engineer 與 Technical PM。不用寫程式。
看完八集，你能畫出一個雲端產品的樣子，聽得懂研發在說什麼，也問得出關鍵的問題。

## The running example: Vortex 茶鋪

A fictional bubble-tea chain with an ordering app (看菜單、下單、付款、收到「可以取餐」通知、查訂單).
Everyone in the audience has used one, nobody needs domain knowledge, and it grows naturally:

| Unit | What happens to Vortex 茶鋪 |
|---|---|
| 1 | One small app. We follow a single order through it |
| 2 | Business grows; the single backend becomes the bottleneck and is split into services |
| 3 | "在我電腦上可以跑": every service gets packaged as an image |
| 4 | The whole app starts on one laptop; one service is restarted while the rest keep going |
| 5 | Friday lunch rush across many machines: who places and replaces the copies |
| 6 | Headquarters in the public cloud, a machine in every shop, or both |
| 7 | A new version with a bug reaches customers, and is rolled back |
| 8 | A real Friday-noon incident, found with logs, metrics and alerts |
| 9 | Everything re-applied to a different product: Cloud VMS |

Recurring devices (so nine videos feel like one course): the `研發術語` cutaways and the term card
(a simplified cloud architecture diagram that gains tiles every unit); the order ticket「小單」as the character
that travels through the system; the tea shop itself as the analogy (櫃檯、吧台、帳本、倉庫); every
video opens on a concrete moment, has one demonstration, and closes with 三句話帶走 + 問研發的一句話 +
a hook into the next unit.

## Units

Each row is the user's outline; the last column is how the demonstration is shown (animated
simulation of Vortex 茶鋪's system, not a recording of a real cluster).

| # | 片名 | 學員應該能回答 | 示範 | 主要取材（參考包） | 預估 |
|---|---|---|---|---|---|
| 1 | 一個雲端產品，實際由什麼組成？ | 前端、後端、資料庫、儲存各做什麼？機器在哪裡？ | 跟著一張訂單，畫出一次操作經過的完整路徑 | M01-S03、S04 | 5–6 分 |
| 2 | 為什麼要拆成微服務？ | 服務如何互相呼叫？何時需要等待？拆開有哪些代價？ | 讓付款服務變慢，再讓通知服務變慢，看其他功能 | M03-S01–S05 | 5–6 分 |
| 3 | Docker 與容器解決什麼問題？ | 程式、映像檔、容器有何不同？ | 同一個映像啟動兩份容器 | M02-S01–S04 | 5–6 分 |
| 4 | 多個服務如何共同運作？ | 服務如何找到彼此？資料存哪裡？ | 在一台電腦啟動完整應用，重啟其中一個服務 | M02-S05–S07、M03-S07 | 5–6 分 |
| 5 | Kubernetes 為什麼出現？ | 誰安排服務跑在哪台機器？誰維持副本數？ | 增加副本、刪除一份，看系統補回 | M04 | 5–6 分 |
| 6 | 公雲、地端與混合部署 | 誰負責機器、網路、儲存、升級？搬遷要改什麼？ | 同一個應用的兩種部署，逐項比責任 | M01-S05–S07、M08-S01 | 5–6 分 |
| 7 | 如何把新版本送到客戶面前？ | 測試環境、正式環境、逐步更新、版本回復是什麼？ | 發布有問題的版本，再回復服務 | M05 | 5–6 分 |
| 8 | 上線之後會遇到什麼？ | 如何辨認容量不足、依賴失敗、資料庫問題與服務異常？ | 用日誌、指標與告警定位一次故障 | M06 | 6–7 分 |
| 9 | 結業篇：用這八件事看懂 Vortex（Cloud VMS） | 管理、影片、事件各走哪條路？哪些答案要換？ | 把Vortex 茶鋪的圖，一格一格換成影像系統 | M07、M08、capstone | 6–8 分 |

Unit 9 is not in the user's table. It is where "Cloud VMS as an example when everything is
learned" lives; drop or reshape it at the audit if a different closing is wanted.

## Per-unit plan

### 1. 一個雲端產品，實際由什麼組成？
- Hook: 按下「送出訂單」到「訂單成立」只有三秒。這三秒，訂單去了哪裡？
- Beats: 前端（你看得到、摸得到的那一面，跑在你的手機上）→ 後端（做決定的人：算錢、檢查、接單）→
  資料庫（查得到的帳本）→ 儲存（放大檔案的倉庫；資料庫只記它放在哪）→ 機器在哪裡（雲端是別人機房裡
  租來的電腦；四個角色不等於四台機器）。
- Demo: one order, six numbered steps, drawn as a path. Then the same path with one part missing.
- Close: 知道路徑，才問得出「卡在哪一段」。

### 2. 為什麼要拆成微服務？
- Hook: 週五中午買一送一，結帳一卡，連菜單都打不開。
- Beats: 一個大後端的好處與痛處 → 按責任拆開（菜單、訂單、付款、通知）→ API 是窗口 →
  同步：要答案才能繼續，所以要等 → 非同步：交代完就走，用佇列排隊 → 等待要有上限（逾時）。
- Demo: 付款變慢 → 下單跟著等，菜單照常；通知變慢 → 訂單照樣成立，通知晚到。
- Costs: 網路會慢會斷、要維護的東西變多、問題更難追、資料不在同一處。服務數量不是成績單。

### 3. Docker 與容器解決什麼問題？
- Hook: 「在我電腦上明明可以跑。」
- Beats: 程式要的不只是程式（套件、版本、設定）→ 映像檔 = 封好的一整份 → 容器 = 依映像啟動、正在
  跑的那一份 → 和虛擬機差在哪（共用核心，所以輕）→ 映像倉庫。
- Demo: one image, two containers; change one container, the image is untouched.

### 4. 多個服務如何共同運作？
- Hook: 六個容器都啟動了，下單卻失敗：它們找不到彼此。
- Beats: 用名字找服務，不用記位址 → 設定與機密（secret）和程式分開 → 容器可以丟，資料不能丟（儲存卷）→
  一份設定描述整組服務（Compose）。
- Demo: start the whole app on one laptop, restart the order service, orders are still there.

### 5. Kubernetes 為什麼出現？
- Hook: 一台電腦撐不住週五中午；二十台機器，誰來排班？
- Beats: 期望狀態（我要三份）→ 排程（放哪台）→ 自我修復（少一份就補）→ Service 是不變的入口 →
  K8s 不會替你解決的事（資料庫、爛設計、共同依賴）。
- Demo: scale 3 → 6, delete one, watch it come back.

### 6. 公雲、地端與混合部署
- Hook: 同一套Vortex 茶鋪，放雲端一個月帳單一張；放門市，颱風天斷網還能點餐。
- Beats: 位置 vs 責任 → 責任分工表（機器、網路、儲存、升級）→ 混合 → 搬家要改什麼（位址、資料、
  權限、升級方式、誰半夜起床）。
- Demo: the same app in two deployments, responsibility lights up row by row.

### 7. 如何把新版本送到客戶面前？
- Hook: 新版上線十分鐘，所有珍奶都變成零元。
- Beats: 測試環境 / 正式環境 → 版本要認得出內容 → 逐步更新（先給一小群）→ 觀察 → 回復 →
  回得去的是程式，資料不一定。
- Demo: release the bad version to 10 %, see the signal, roll back.

### 8. 上線之後會遇到什麼？
- Hook: 週五 12:07，客服電話響了：「App 好慢。」
- Beats: 四種常見病（容量不足、依賴失敗、資料庫問題、服務異常）各自的症狀 → 日誌、指標、告警各回答
  什麼 → 從症狀回推路徑（回到第一集的那張圖）。
- Demo: one incident, located step by step.

### 9. 結業篇：用這八件事看懂 Cloud VMS
- The eight questions asked again of a video-surveillance product; what stays the same and what
  changes (影片很大、頻寬有限、斷網還要錄). Uses the reference package's 青禾 case and numbers.

## Production plan

- One look for the whole course (TREATMENT.md), chosen with look tests on the unit 1 hook.
- Voice: ElevenLabs Eleven v4, Taiwan Mandarin (Yu), emotion map with few peaks.
- Order of delivery: units 1 and 2 first (user, 2026-11-13: "Start by doing chapter 1 & chapter 2
  and I will audit when ALL is done"); units 3–9 after the audit, reading the matching reference
  modules in full when each script is written.
