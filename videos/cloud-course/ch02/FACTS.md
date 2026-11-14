# FACTS — 第 2 集｜為什麼要拆成微服務？

| # | Claim (scene) | Basis | Status |
|---|---|---|---|
| 1 | 所有功能寫在同一個程式、一起上線，稱為單體式架構；初期簡單合理 (S02) | Fowler & Lewis, "Microservices" (2014); Fowler, "MonolithFirst" (2015) | Standard |
| 2 | 單體長大後的痛處：小改動要整體重新上線、某部分吃光資源拖慢其他部分、多組人改同一份程式互相影響 (S02) | Fowler & Lewis (2014); reference M03-S01 | Standard; the examples are illustrative |
| 3 | 微服務按責任拆分，各自管理自己的資料、可各自更新與擴充 (S03) | Fowler & Lewis (2014): organised around business capabilities, decentralised data, independently deployable; reference M03-S01, S04 | Standard |
| 4 | API 是服務之間約定的介面：要帶什麼、會回什麼 (S04) | Reference M03-S02 | Standard |
| 5 | 同步呼叫：呼叫端等待回應才繼續；付款結果是訂單成立的前提 (S05) | Reference M03-S02 | Standard; the business rule is illustrative |
| 6 | 非同步：把訊息放進訊息佇列後即可繼續，由接收端稍後處理 (S05) | Reference M03-S03 | Standard |
| 7 | 示範數字：付款 1 秒 → 8 秒、逾時 5 秒、下單 3 秒、通知晚半分鐘 (S06, S07) | — | Illustrative numbers |
| 8 | 付款變慢時菜單不受影響 (S06) | Holds when the menu path does not call payment and does not share the exhausted resource | Illustrative; true for the system as drawn |
| 9 | 等待沒有上限時，等候中的請求累積，會拖垮呼叫端 (S06) | Google SRE Book, ch. 22 "Addressing Cascading Failures"; reference M03-S05 | Standard |
| 10 | 逾時是為一次等待設的時間上限 (S06) | Reference M03-S05, glossary 逾時 | Standard |
| 11 | 逾時後不確定對方是否已完成（錢可能已扣） (S08) | Reference M03-S05: 「收到逾時，不一定代表對方完全沒有執行」 | Standard; the remedy (idempotency) is not taught in this unit |
| 12 | 拆開的代價：網路不可靠、要部署與維運的單位變多、跨服務問題較難追查 (S08) | Fowler, "Microservice Trade-Offs" (2015); reference M03-S01 | Standard |
| 13 | 產品與團隊都小時，整理良好的單一後端常更省事 (S08) | Fowler, "MonolithFirst" (2015); reference M03-S01 | Standard, stated as "往往" |
| 14 | 單體 = monolith；微服務 = microservices (S04T) | Fowler & Lewis (2014) | Standard |
| 15 | 最常見的 API 風格是 REST，資料多半用 JSON 傳 (S04T) | General practice (e.g. Postman State of the API reports) | Standard, as "最常見" and "多半" |
| 16 | 外部請求通常先到一個總窗口（API gateway）再轉給對的服務；AWS 的服務就叫 API Gateway (S04T) | Amazon API Gateway developer guide ("front door" for applications); API gateway pattern (microservices.io) | Standard, as "通常" |
| 17 | 同一服務有多份時，由負載平衡器把請求分下去；AWS 的叫 ELB (S04T) | Elastic Load Balancing user guide (distributes incoming traffic across targets) | Standard; "平均" is a simplification of the routing algorithms |
| 18 | API Gateway 與 ELB 都在 Vortex 的架構圖上 (S04T) | Diagram 1; summary row 「API 入口與請求分流：原圖列出 API Gateway／ELB」 | Diagram lists them; which API uses which entry is unconfirmed and not stated |
| 19 | sync / async / timeout 是研發常直接說的英文 (S07T) | Usage | Standard |
| 20 | 訊息佇列 = message queue；AWS 最基本的佇列服務是 SQS (S07T) | Amazon SQS developer guide (message queuing service) | Standard |
| 21 | SNS 把一則訊息同時發給所有訂閱者，也常用來送手機推播 (S07T) | Amazon SNS developer guide (pub/sub; mobile push notifications); diagram 2 (SNS → Push Notification) | Standard |
| 22 | SES 專門寄 Email (S07T) | Amazon SES developer guide; diagram 2 (SES → Email Notification) | Standard |
| 23 | Kinesis 接收持續不斷的資料流，例如大量設備送上來的資料 (S07T) | Amazon Kinesis Data Streams developer guide (real-time streaming data) | Standard; the example is generic, not a statement of what Vortex streams |
| 24 | SQS、SNS、SES、Kinesis、MQ 都在 Vortex 的圖上；MQ 也是佇列類 (S07T) | Diagram 1 (SQS, SNS, SES, Kinesis, MQ) and diagram 2; Amazon MQ developer guide (managed message broker) | Diagram lists them |
| 25 | Lambda 有事件進來才執行一小段程式，執行完就結束，不用自己管機器；這種做法叫 serverless (S07T) | AWS Lambda developer guide (run code without provisioning or managing servers; event-driven) | Standard, simplified |
| 26 | REST：用網址指出要的資源，再指定動作（查、新增、刪）(S04T) | Fielding (2000), ch. 5; common HTTP usage (GET / POST / DELETE on a resource URL) | Standard, simplified; `GET /orders/A-12` on screen is an illustrative example |
| 27 | JSON 長得像填好的表單：一行一個欄位（名稱：內容）(S04T) | RFC 8259 (objects as name/value pairs) | Standard, as an analogy; the on-screen snippet is illustrative |
| 28 | 一則訊息同時發給所有訂閱者的做法叫 pub/sub (S07T) | Amazon SNS developer guide (publish/subscribe) | Standard |
| 29 | 持續不斷的資料流，研發稱為串流 (streaming) (S07T) | Amazon Kinesis Data Streams developer guide | Standard |

Vendor names appear only in the 研發術語 scenes (S04T, S07T).
Not claimed: that Vortex 茶鋪's split into exactly four services is the right design for any real
product, or any vendor/product capability.
