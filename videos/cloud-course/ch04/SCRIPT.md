# 第 4 集｜多個服務如何共同運作？

<!--
Course: 雲端產品是怎麼跑起來的 (COURSE.md). Example: Vortex 茶鋪 (fictional); the real product Vortex appears
only as a one-line reference (COURSE.md `## Focus`). R&D terms are written into the scenes from the start.
EMOTION is the scene baseline. PEAK lines: `PEAK: tag | exact phrase | return tag` (several per scene allowed).
Voice direction (user, 2026-11-14): emotional and attention-holding, not exaggerated. VISUAL is direction for
the storyboard, not spoken.
-->

## S01 | 五個綠燈，一張失敗的訂單
EMOTION: warm
PEAK: curious | 每個服務都好好的，為什麼合在一起就不行？ | warm
NARRATION:
五個容器都亮了綠燈：菜單、訂單、付款、通知，再加一個資料庫。看起來一切正常。可是一下單，畫面跳出四個字：訂單失敗。每個服務都好好的，為什麼合在一起就不行？因為它們找不到彼此。這一集，我們讓一整組服務一起動起來。
VISUAL:
Cold open: five boxes with green lamps; the phone shows 訂單失敗; the boxes face away from each other with no lines between them. Title card.

## S02 | 用名字找，不記位址
EMOTION: warm
PEAK: playful | 明天就找不到人了。 | warm
NARRATION:
訂單服務要呼叫付款服務，得先知道它在哪裡。每個容器都有一個位址，一串數字，研發叫它 IP。問題是，容器隨時會被丟掉重來，每重來一次，位址就換一個。把位址寫死在程式裡，明天就找不到人了。所以服務之間不記位址，改記名字。訂單服務只要說「我要找付款」，就有一本通訊錄告訴它現在的位址。這件事叫服務探索，service discovery。那本通訊錄，最常見的就是 DNS。你平常打網址就能連到網站，背後查的也是它。Vortex 的架構圖上，負責 DNS 的服務叫 Route 53。
VISUAL:
Each box wears an address plate (IP); 付款 is remade and its number changes; a note with the old number leads nowhere. The directory: name → current address. Signs 服務探索 / Service discovery, DNS / 網域名稱系統; a browser address bar; AWS tile Route 53 with the Vortex mark.

## S03 | 設定：同一包，不同環境
EMOTION: warm
PEAK: curious | 難道為了改一個位址，要整包重做？ | warm
NARRATION:
找到彼此之後，還有一件事。同一個映像檔，在測試環境要連測試用的資料庫，上了正式環境，要連正式的那一個。難道為了改一個位址，要整包重做？不用。這種會跟著環境變的東西，叫做設定，英文是 config。設定不包進映像檔，等到啟動容器的時候，再交給它。最常見的交法，叫環境變數。在 AWS 上，集中放設定的地方叫 Parameter Store，Vortex 的圖上也有它。
VISUAL:
One kit, two environments (測試環境 / 正式環境), each with its own database. A settings card handed to the box at start: sign 設定 / Config, chip 環境變數 Environment variable; AWS tile Parameter Store with the Vortex mark.

## S04 | 機密要鎖起來
EMOTION: thoughtful
PEAK: thoughtful, serious | 誰拿到映像檔，誰就拿到密碼。 | thoughtful
NARRATION:
設定裡面，有一種特別危險：密碼、金鑰、憑證。它們都是用來證明「我有權限」的東西，研發統稱為 secret，中文可以說機密。機密絕對不能包進映像檔。映像檔會被複製到很多地方，誰拿到映像檔，誰就拿到密碼。機密要放進專門的保險箱，只有該拿的服務才拿得到，而且要能換、能作廢。AWS 上的保險箱，叫 Secrets Manager。還有一個常見的誤會：檔名取作 secret，不代表裡面已經加密。
VISUAL:
Three items (密碼, 金鑰, 憑證): sign 機密 / Secret. A key sealed inside a kit gets copied with every copy of the kit (red). The safe: only the right box's pass opens it; a key swapped and an old one struck out. AWS tile Secrets Manager. A file named secret.txt lying open.

## S05 | 容器可以丟，資料不能丟
EMOTION: warm
PEAK: thoughtful, serious | 有儲存卷，不等於有備份。 | warm
NARRATION:
上一集留了一個問題：容器壞了就丟掉換新的，那它裡面的資料呢？跟著一起不見。所以要留下來的資料，不能放在容器自己肚子裡，要放在容器外面的一塊空間，再接給容器用。這塊空間叫儲存卷，英文是 volume。容器換了，新的那個接上同一個儲存卷，資料都還在。不過要小心：儲存卷如果就在同一台機器上，機器壞了，資料一樣救不回來。有儲存卷，不等於有備份。所以像資料庫這種最怕掉資料的東西，很多團隊乾脆交給雲端代管。Vortex 圖上的 Aurora、DynamoDB 都是這一類，還有一個 DocumentDB，存的是一份一份像 JSON 的文件。
VISUAL:
A discarded box takes its order slips with it. A drawer outside the box, plugged into it: sign 儲存卷 / Volume. Box swapped, same drawer, slips still there. Then the whole machine fails (red strike) and the drawer goes with it. Managed databases outside the machine: tiles Aurora, DynamoDB (lit), DocumentDB (new, with a JSON-like document).

## S06 | 快取
EMOTION: warm
PEAK: playful | 就像店員把最常被問的價錢，直接貼在櫃檯上。 | warm
NARRATION:
資料庫旁邊，還常常站著一個幫手。菜單一天被看好幾萬次，內容卻很少變。每次都跑去資料庫查，太浪費了。所以把常用的答案先抄一份，放在手邊，下次直接拿，快很多。就像店員把最常被問的價錢，直接貼在櫃檯上。這個做法叫快取，英文是 cache。做快取最有名的軟體叫 Redis；Vortex 的圖上，這個角色是 Redis 的近親，Valkey。
VISUAL:
Sign 快取 / Cache. A counter of menu views racing up; each request walking all the way to the ledger; then a small board by the counter holding the common answers, requests served at once. Price notes stuck on the counter. Chip Redis; AWS tile Valkey with the Vortex mark.

## S07 | 一份清單，整組啟動
EMOTION: warm
PEAK: confident | 一個指令，整組一起啟動。 | warm
NARRATION:
現在東西很多了：五個服務，各自的設定、機密、儲存卷，還有誰要比誰先啟動。一個一個手動來，一定會漏。所以研發會把整組服務寫成一份清單：有哪些容器、各用哪個映像檔、接哪個儲存卷、誰依賴誰。一個指令，整組一起啟動。在自己的電腦上做這件事，最常用的工具叫 Docker Compose。
VISUAL:
The pile: five boxes, cards, keys, drawers, arrows of who starts first. One sheet listing them (containers, images, volumes, depends-on). One lever: everything starts in order. Chip Docker Compose.

## S08 | 示範：刪掉訂單服務
EMOTION: warm
PEAK: playful | 現在，把訂單服務的容器直接刪掉。 | warm
PEAK: optimistic | 還在。 | warm
NARRATION:
來試試看。一個指令，整組服務在一台筆電上啟動，全部亮綠燈。下一張單，訂單成立。現在，把訂單服務的容器直接刪掉。下單的畫面開始轉圈，可是菜單照樣打得開。幾秒後，新的訂單容器啟動了，位址換了一個，付款服務照樣用名字找到它。那剛才那張訂單呢？還在。它記在儲存卷裡，沒有跟著容器走。不過，要是這台筆電沒電了，整組服務會一起停。全部擠在同一台機器上，就有這個風險。
VISUAL:
Demonstration (示意) with a control desk on one laptop: start all; an order succeeds; delete the 訂單 box; order spinner while the menu still opens; a new 訂單 box with a new address plate; 付款 finds it by name; the earlier order is still in the drawer. Then the laptop's battery empties and everything stops together.

## S09 | 帶走三句話
EMOTION: warm
PEAK: curious | 誰來決定哪個容器放哪一台？ | warm
NARRATION:
先把今天的名字放回圖上：Route 53、Parameter Store、Secrets Manager、Valkey、DocumentDB，又補上五格。帶走三句話。第一，服務之間用名字找彼此，位址交給 DNS 去查。第二，設定和機密放在映像檔外面，機密要鎖進保險箱。第三，容器可以丟，資料要放在外面，而且儲存卷不等於備份。下次看架構圖，可以問研發一句：這個服務重啟之後，哪些資料還在？它的密碼放在哪裡？不過，一台筆電撐不住週五中午。服務要放到二十台機器上，誰來決定哪個容器放哪一台？壞了誰來補？下一集，Kubernetes。
VISUAL:
The term card takes five new tiles. Takeaway card, question card, teaser (one laptop under a Friday-noon flood; twenty machines and a pile of boxes with nobody assigning them), next-episode card 第 5 集｜Kubernetes 為什麼出現？

