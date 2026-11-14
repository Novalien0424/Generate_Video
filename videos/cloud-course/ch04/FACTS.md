# FACTS — 第 4 集｜多個服務如何共同運作？

| # | Claim (scene) | Basis | Status |
|---|---|---|---|
| 1 | 每個容器都健康，服務之間找不到彼此時操作仍會失敗 (S01) | Follows from 2–3 | Illustrative story |
| 2 | 容器有位址 (IP)；容器重建後位址通常會變 (S02) | Docker networking docs; Kubernetes docs (Pod IPs are ephemeral) | Standard; the narration says 「每重來一次，位址就換一個」 without 通常 (a simplification kept after the review); the `10.0.0.x` numbers are illustrative |
| 3 | 服務以名稱找彼此，由目錄查出目前位址：服務探索 (service discovery)，最常見的是 DNS (S02) | Docker Compose networking docs (service name resolution); Kubernetes "DNS for Services and Pods"; reference M03-S07 | Standard |
| 4 | 瀏覽器以網址連到網站，同樣先查 DNS (S02) | RFC 1034/1035; reference M03-S07 | Standard |
| 5 | Vortex 架構圖上負責 DNS 的服務是 Route 53 (S02) | Diagram 1 (Browser & App → Route53); Amazon Route 53 developer guide | Diagram lists it; whether internal service discovery also uses it is not stated. On screen the web lookup is a generic example (`www.example.com` → `203.0.113.10`, both documentation values), not a Vortex hostname; the tile and plate dock on neither lookup |
| 6 | 隨環境而變的內容稱設定 (config)，不放進映像檔，啟動容器時提供；常見做法是環境變數 (S03) | The Twelve-Factor App, III. Config; Docker docs (environment variables); reference M02-S05 | Standard |
| 7 | AWS 上可集中存放設定的是 Parameter Store；Vortex 圖上有它 (S03) | AWS Systems Manager Parameter Store user guide; diagram 1 | Standard; diagram lists it |
| 8 | 密碼、金鑰、憑證（都用來證明權限）統稱 secret，中文說機密，不可放進映像檔；映像檔被複製，內含的密碼隨之外流 (S04) | OWASP Secrets Management Cheat Sheet; Docker docs (build secrets); reference M02-S05 | Standard |
| 9 | 機密放在專用的保管服務，限制誰能讀，並可更換、作廢 (S04) | AWS Secrets Manager user guide (access control, rotation); OWASP cheat sheet | Standard |
| 10 | AWS 的機密保管服務叫 Secrets Manager (S04) | AWS Secrets Manager user guide; it is on diagram 1 (not said in the narration) | Standard |
| 11 | 檔名叫 secret 不代表已加密 (S04) | Reference M02-S05; Kubernetes docs (Secrets are base64-encoded, not encrypted by default) | Standard |
| 12 | 容器刪除後，只存在容器內的資料會消失；要保留的資料放在儲存卷 (volume)，新容器可接回同一儲存卷 (S05) | Docker docs "Volumes"; reference M02-S06 | Standard |
| 13 | 儲存卷若在同一台機器上，機器故障時資料仍可能遺失；儲存卷不等於備份 (S05) | Reference M02-S06 | Standard; the narration says 「救不回來」 for the case where the machine and its disk are lost (a simplification kept after the review) |
| 14 | 許多團隊把資料庫交給雲端代管；Vortex 圖上的 Aurora、DynamoDB 屬於這類 (S05) | AWS docs (Aurora and DynamoDB are managed services); diagrams 1 and 2 | Standard; "很多團隊" is a general statement |
| 15 | DocumentDB 儲存類似 JSON 的文件 (S05) | Amazon DocumentDB developer guide (JSON document database, MongoDB-compatible) | Standard; what Vortex keeps in it is unconfirmed and not stated |
| 16 | 快取 (cache) 把常用答案放在記憶體，減少查詢資料庫 (S06) | Amazon ElastiCache user guide (caching strategies) | Standard; `38,000` views is an illustrative number |
| 17 | 最有名的快取軟體是 Redis；Valkey 是 Redis 的近親（由 Redis 分支出來的開源專案），在 Vortex 圖上 (S06) | valkey.io (Linux Foundation project forked from Redis in 2024); diagram 1 (Valkey) | Standard; what Vortex caches is not stated |
| 18 | 一份檔案描述整組容器、映像檔、儲存卷與相依順序，一個指令啟動：Docker Compose (S07) | Docker Compose docs; reference M02-S07 | Standard |
| 19 | 刪除一個服務的容器：其他服務照常；新容器位址不同但仍可用名稱找到；存在儲存卷的訂單仍在 (S08) | Follows from 3 and 12 | Illustrative demonstration (示意) |
| 20 | 全部服務在同一台機器上，機器停擺時會一起停 (S08) | Reference M02-S07 | Standard |

Not claimed: that Vortex uses Docker Compose, environment variables or volumes in any particular
way; what Vortex stores in DocumentDB, Valkey or Parameter Store; Route 53's role inside the cluster.

Term note (2026-11-14, after the independent review): `secret` is rendered 機密 (as in AWS's Traditional Chinese
usage of 機密 / 秘密), not 密鑰: in Taiwan 密鑰 reads as a cryptographic key, and 金鑰 is one of the three examples.
