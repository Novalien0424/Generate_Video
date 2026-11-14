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

Not claimed: that Vortex 茶鋪's split into exactly four services is the right design for any real
product, or any vendor/product capability.
