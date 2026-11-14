# FACTS — 第 3 集｜Docker 與容器解決什麼問題？

| # | Claim (scene) | Basis | Status |
|---|---|---|---|
| 1 | 同一份程式在另一台機器啟動失敗，常因相依套件或版本不同 (S01, S02) | Docker docs "What is Docker?"; reference M02-S01 | Standard; the Monday story is illustrative |
| 2 | 程式執行需要語言執行環境、套件與系統工具，稱相依套件 (dependency) (S02) | General practice; reference M02-S01 | Standard; `Python 3.12` / `Python 3.9`, `套件 ×14` on screen are illustrative (changed from Go after the review: a compiled Go service does not need the Go toolchain on the server, so Go was a poor example of a runtime mismatch) |
| 3 | 映像檔 (image) 把程式與其所需檔案封成一包，建立後內容不變 (S03) | Docker docs "What is an image?" (images are immutable) | Standard |
| 4 | 封裝步驟寫在 Dockerfile，依它產生映像檔稱 build (S03) | Docker docs (Dockerfile, docker build) | Standard; the four lines on screen are a simplified illustration, not real syntax |
| 5 | 容器 (container) 是依映像檔啟動、正在執行的實例；可停止、刪除、重建；彼此隔離 (S04) | Docker docs "What is a container?"; reference M02-S02 | Standard |
| 6 | 問版本看映像檔，問跑幾份看容器 (S04) | Reference M02-S02 | Standard |
| 7 | Docker 是最常見的建立與執行容器的工具 (S04) | Docker docs; general usage | Standard, as "最有名的" |
| 8 | 同一映像檔可啟動多個容器；容器內的變更不會改到映像檔或其他容器；重啟一個新容器只要幾秒 (S05) | Docker docs; reference M02-S02 | Standard; `3 秒` is an illustrative number |
| 9 | 虛擬機各有完整作業系統，較大、開機較慢；容器共用主機作業系統核心，較小、啟動快 (S06) | Docker docs "What is a container?" (containers vs VMs); reference M02-S03 | Standard, simplified (Linux containers share the Linux kernel; on Windows/Mac a Linux VM may sit underneath, not mentioned) |
| 10 | 虛擬機與容器常一起用：在租來的虛擬機裡跑容器 (S06) | Reference M02-S03 | Standard |
| 11 | AWS 的虛擬機服務叫 EC2 (S06) | Amazon EC2 user guide | Standard; a general AWS fact, not a statement about Vortex |
| 12 | 映像檔存放在映像倉庫 (registry)；上傳 push、下載 pull；版本以標籤 (tag) 辨識 (S07) | Docker docs "What is a registry?"; reference M02-S04 | Standard |
| 13 | 看標籤可以核對測試與正式環境用的是不是同一份映像檔 (S07) | Reference M02-S04 | Standard as worded (a check, not a guarantee: a tag can be moved, strict identity is by digest; not taught here). Reworded after the review, which found the earlier 「就能確定…是同一包」 too strong |
| 14 | 公開倉庫最有名的是 Docker Hub；公司映像檔放私有倉庫 (S07) | Docker Hub docs | Standard |
| 15 | Vortex 的架構圖上有 ECR（AWS 的映像倉庫）(S07) | `input/vortex-architecture/` diagram 1; Amazon ECR user guide | Diagram lists it |
| 16 | ECS 與 EKS 是 AWS 代為執行容器的服務：指定映像檔與份數，服務會拉取、啟動並補足 (S08) | Amazon ECS developer guide (services maintain the desired count); Amazon EKS user guide | Standard, simplified |
| 17 | EKS 用的是 Kubernetes (S08) | Amazon EKS user guide | Standard |
| 18 | Vortex 圖上有 ECR、ECS、EKS，可見 Vortex 的後端有用到容器 (S08) | Diagrams 1 and 2; summary row 「後端程式執行：原圖列出 EKS／ECS／Lambda」 | Inference from the diagram, worded as 「看得出來」; which service runs where is unconfirmed and not stated |

Not claimed: Docker licensing or pricing; that a tag guarantees identical content; which Vortex
workloads run on ECS, EKS or Lambda.
