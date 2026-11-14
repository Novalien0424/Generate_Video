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

Terms follow Taiwan usage and the reference glossary: 前端、後端、資料庫、儲存空間（物件儲存）、機房、請求.
Not claimed: any specific cloud vendor, price, or performance figure.
