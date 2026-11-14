---
format: 1920x1080
fps: 30
mode: autonomous
message: 服務用名字找彼此；設定和機密放在映像檔外面；容器可以丟，資料要放在外面，而且儲存卷不等於備份
arc: 冷開場（五個綠燈一張失敗的訂單）→ 服務探索與 DNS → 設定 → 機密 → 儲存卷與代管資料庫 → 快取 → 一份清單 → 示範（刪掉訂單服務）→ 帶走三句話
audience: 需要和研發協作的 Sales Engineer 與 Technical PM（不寫程式）
clock: work/timeline.json (narration); cue times come from work/cues.json, never typed here
groups: A = S01–S03 · B = S04–S06 · C = S07–S09 (one HyperFrames project per group)
---

# 第 4 集｜多個服務如何共同運作？ — storyboard and animation map

How to read this: each scene lists its purpose, the order of reads, and a beat table. A cue is a
quote from that scene's NARRATION; the move for that beat finishes as the quoted words begin.
`pad_after` is silent time after the scene's narration, still part of the scene. Words in `code` are
on-screen text, exactly as written. R&D terms are woven into the scenes (TREATMENT.md `## 研發術語`,
"From unit 3"): the tag `研發術語` is up only while a term is being named; bilingual station signs,
text-only chips, official AWS tiles and the `Vortex 參考` plate come from the terms kit; the term
card appears once near the end with this unit's new tiles. Voice direction (user, 2026-11-14):
emotional and attention-holding, not exaggerated, so the picture should answer the voice's turns
(小單's reaction on every PEAK line in SCRIPT.md).

Recurring elements (shared library): 小單 · the phone with the Vortex 茶鋪 app · stations and lines ·
the board · the crate (an image: sealed, with a version label) · the box on a treadmill (a running
container, first seen in episode 1's term aside) · the bin · label chips · the `示意` badge and control
desk · the takeaway, question and next-episode cards.

## Scene S01 — 五個綠燈，一張失敗的訂單
- group: A
- pad_after: 2.2
- purpose: the puzzle: every container is healthy and the order still fails, because the services cannot find each other; land the title
- reads: five green lamps → their names → all normal → place an order → 訂單失敗 → why → they cannot find each other → the title
- hold: the title card, for the whole pad
- transition_in: none (frame 0 is a finished picture: five running boxes on one laptop outline, lamps dark, the phone at left)
- sound: five lamp clicks rising; a tap; the failure tone; bed drops out on the failure and enters under the title

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「五個容器都亮了綠燈」 | five boxes | the five lamps turn green one after another | — | medium on the boxes |
| 2 | 「菜單、訂單、付款、通知」 | plates | name plates flip on four boxes, one on each word: `菜單` `訂單` `付款` `通知` | flip | — |
| 3 | 「再加一個資料庫」 | fifth box | the fifth plate: `資料庫` (the ledger picture on its box) | flip | — |
| 4 | 「一切正常」 | board | the board flaps `全部正常` | flap cascade | — |
| 5 | 「一下單」 | phone | on the phone `送出訂單` is pressed; 小單 leaves the phone | ring spreads | to the phone |
| 6 | 「訂單失敗」 | phone, board | the phone shows `訂單失敗` in red; the board flaps to `訂單失敗` | hard hit on the word | small punch-in |
| 7 | 「為什麼合在一起就不行」 | boxes | all five lamps still green; a `？` over the group | from oversize | pull back to boxes and phone |
| 8 | 「找不到彼此」 | 小單 | 小單 stands at the `訂單` box and looks for a way to `付款`: no line runs between any two boxes; each box faces away | boxes turn away | push to 小單 |
| 9 | 「讓一整組服務一起動起來」 | title | the title card: `第 4 集` `多個服務如何共同運作？` small `雲端產品是怎麼跑起來的` | mask/line reveal | settles; hold |

## Scene S02 — 用名字找，不記位址
- group: A
- pad_after: 1.5
- purpose: containers have addresses that change whenever they are remade, so services look each other up by name: service discovery, DNS, Route 53
- reads: where is 付款 → every container has an address (IP) → remade, the address changes → a hard-coded address is lost tomorrow → remember names → a directory answers → service discovery → DNS → the same thing as a web address → Route 53
- transition_in: the title card's line becomes the line between `訂單` and `付款`
- sound: plate flaps; a bin thud; a red strike; a clear chime when the directory answers

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「得先知道它在哪裡」 | two boxes | `訂單` and `付款` apart on the line, a gap between them; a `在哪裡？` plate | from oversize | medium |
| 2 | 「每個容器都有一個位址」 | address plates | an address plate on each box: `10.0.0.12` and `10.0.0.27` | flap | — |
| 3 | 「研發叫它 IP」 | sign | the ink tag `研發術語` slides in top-left; a small sign on one plate: `位址` over `IP` | flip | push to the plate |
| 4 | 「丟掉重來」 | 付款 | the `付款` box is tipped into the bin and a new one unfolds | tips out, unfolds | to 付款 |
| 5 | 「位址就換一個」 | plate | its plate flaps from `10.0.0.27` to `10.0.0.41` | flap | — |
| 6 | 「寫死在程式裡」 | note | `訂單` holds a note: `付款＝10.0.0.27` | typed on | to 訂單 |
| 7 | 「明天就找不到人了」 | empty lot | 小單 follows the note to `10.0.0.27`: an empty lot; a red strike on the note | travels, hard hit on the word | follows |
| 8 | 「改記名字」 | note | the note is rewritten: `付款` | retypes | back to 訂單 |
| 9 | 「我要找付款」 | speech mark | a speech mark from `訂單`: `我要找付款` | from the top edge | — |
| 10 | 「一本通訊錄」 | directory | a flap board answers, rows `付款 → 10.0.0.41` `菜單 → 10.0.0.15` `通知 → 10.0.0.33`; the `付款` row lights and a line draws from `訂單` to `付款` | board drops in; line draws | widen |
| 11 | 「這件事叫服務探索」 | sign | sign over the scene: `服務探索` | flip | — |
| 12 | 「service discovery」 | sign | second line: `Service discovery` | typed on | — |
| 13 | 「最常見的就是 DNS」 | directory title | the directory's title plate: `DNS` over `網域名稱系統` | flip | push to the directory |
| 14 | 「打網址就能連到網站」 | address bar | a separate, generic web lookup beside the tea shop's board: a browser address bar `www.example.com` asks and gets its own answer `203.0.113.10` back (not a row of the tea shop's board; a dotted link joins the two lookups on 「查的也是它」 and retracts before the next beat) | from the left edge | — |
| 15 | 「負責 DNS 的服務叫 Route 53」 | AWS tile | official icon tile `Route 53` and the `Vortex 參考` plate land as their own pair under a row label `DNS 服務`, docked on neither lookup (changed after the reviews: the tile must not sit on the tea shop's directory or on a specific hostname); the `研發術語` tag leaves | snaps in | hold |

## Scene S03 — 設定：同一包，不同環境
- group: A
- pad_after: 0.5
- purpose: what differs between environments is configuration: kept out of the image and handed to the container at start; environment variables; Parameter Store
- reads: one more thing → one image, test and production → rebuild for one address? → no → 設定 / Config → outside the image → handed over at start → environment variable → Parameter Store
- transition_in: the lines between the boxes stay; 小單 picks up one crate
- sound: two zone plates; a wrench clink; a clean snap on 不用; a card sliding through a slot

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「還有一件事」 | 小單, crate | the boxes now linked by lines; 小單 holds one sealed crate `訂單 v2.0` | — | medium |
| 2 | 「在測試環境」 | left zone | a zone plate `測試環境` with its own ledger `測試資料庫` | from the left edge | widen |
| 3 | 「上了正式環境」 | right zone | a zone plate `正式環境` with its own ledger `正式資料庫` | from the right edge | — |
| 4 | 「要整包重做」 | crate | a wrench pries at the crate's lid; behind it a stack of near-identical crates looms; a `？` | — | push to the crate |
| 5 | 「不用」 | wrench | the wrench is put down; the crate stays sealed | hard hit on the word | — |
| 6 | 「叫做設定」 | sign | the ink tag `研發術語` slides in top-left; a small card beside the crate; its sign: `設定` | flip | — |
| 7 | 「英文是 config」 | sign | second line: `Config` | flip | — |
| 8 | 「設定不包進映像檔」 | card | the card tries the crate's lid and bounces off: it stays outside | bounce | — |
| 9 | 「啟動容器的時候」 | box | the crate unfolds into a running box with a slot in its side | unfolds | — |
| 10 | 「再交給它」 | two boxes | two boxes from the same crate, one in each zone; a card goes into each slot: `DB＝測試資料庫` and `DB＝正式資料庫`; each box links to its own ledger | cards slide in; lines draw | widen to both zones |
| 11 | 「叫環境變數」 | chip | chip on the cards: `環境變數`; small second line `Environment variable` | pop | — |
| 12 | 「叫 Parameter Store」 | AWS tile | official icon tile `Parameter Store` over a rack holding many such cards | snaps in | to the rack |
| 13 | 「Vortex 的圖上也有它」 | mark | the small `Vortex 參考` mark beside the tile; the `研發術語` tag leaves | snaps in | hold |

## Scene S04 — 機密要鎖起來
- group: B
- pad_after: 0.5
- purpose: passwords, keys and certificates are secrets: never inside an image, kept in a vault with controlled access, rotation and revocation; Secrets Manager; a file called secret is not encrypted
- reads: one dangerous kind of setting → 密碼, 金鑰, 憑證 → what they have in common: they prove 我有權限 → secret / 機密 → never in the image → images get copied → whoever has the image has the password → a vault → only the right service → can be replaced and revoked → Secrets Manager → the name is not encryption
- transition_in: cut to the rack of setting cards (group seam: a hard cut); three cards glow
- sound: a low tone under the danger; copies fanning out; a red strike; a vault door; a key swap click

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「有一種特別危險」 | cards | among the setting cards three get a yellow band (the board highlight; never a yellow field) | flap | medium |
| 2 | 「密碼、金鑰、憑證」 | three cards | they come forward as canvas cards with a yellow key tab, named `密碼` `金鑰` `憑證`, one on each word | slide forward | push in |
| 3 | 「我有權限」 | three doors | each of the three cards is held up to a small locked door and the door opens, one after another: what the three have in common (added after the review: the three were named without a plain gloss) | doors pop, open in a quick cascade | — |
| 4 | 「統稱為 secret」 | sign | the ink tag `研發術語` slides in top-left; one sign over the three: `機密` over `Secret` | flip | — |
| 5 | 「絕對不能包進映像檔」 | crate | a key drops toward an open crate and is struck back in red | hard hit on the word | to the crate |
| 6 | 「複製到很多地方」 | copies | a crate with a key inside (seen through its side) copies itself six times along the lines to many machines | copies fan out | wide |
| 7 | 「誰就拿到密碼」 | stranger | at one far machine an unknown hand opens the copy and lifts the key out; red | — | push to that copy |
| 8 | 「專門的保險箱」 | safe | a safe station pops on the line | pop | to the safe |
| 9 | 「只有該拿的服務才拿得到」 | 付款, 菜單 | the `付款` box shows a pass and the safe opens for it; the `菜單` box is turned away | door swings | — |
| 10 | 「要能換」 | key | inside the safe the key is swapped for a new one | swap | push in |
| 11 | 「能作廢」 | old key | the old key is struck out | red strike | — |
| 12 | 「叫 Secrets Manager」 | AWS tile | official icon tile `Secrets Manager` lands on the safe | snaps in | — |
| 13 | 「檔名取作 secret」 | file | a file `secret.txt` lies open on the canvas, its line readable: `password=1234` | from the bottom edge | to the file |
| 14 | 「不代表裡面已經加密」 | mark | a padlock glyph beside the file is struck out; the `研發術語` tag leaves | red strike | hold |

## Scene S05 — 容器可以丟，資料不能丟
- group: B
- pad_after: 0.6
- purpose: data inside a container dies with it; keep it in a volume outside; a volume on the same machine is not a backup; databases are often handed to managed services (Aurora, DynamoDB, DocumentDB)
- reads: last episode's question → the data goes with the container → keep it outside → 儲存卷 / Volume → swap the container, data stays → same machine, machine dies → volume is not backup → managed databases → Aurora, DynamoDB → DocumentDB stores JSON-like documents
- transition_in: the safe closes; the bin from episode 3 slides in with the discarded box
- sound: a bin thud; a plug click; a drawer; the failure tone on the machine; tile clicks

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「上一集留了一個問題」 | bin | the bin with the discarded `訂單` box in it | from the left edge | medium |
| 2 | 「那它裡面的資料呢」 | slips | order slips seen inside the discarded box; a `？` | — | push in |
| 3 | 「跟著一起不見」 | bin | box and slips sink into the bin; 小單 `alarmed` | hard hit on the word | — |
| 4 | 「不能放在容器自己肚子裡」 | box | a fresh running box, slips inside it, struck in red | unfolds; red strike | to the box |
| 5 | 「容器外面的一塊空間」 | drawer | a drawer unit beside the box, outside its outline | from the right edge | widen |
| 6 | 「再接給容器用」 | plug | a connector plugs the drawer into the box; the slips move into the drawer | plug clicks in | — |
| 7 | 「這塊空間叫儲存卷」 | sign | the ink tag `研發術語` slides in top-left; the drawer's sign: `儲存卷` | flip | — |
| 8 | 「英文是 volume」 | sign | second line: `Volume` | flip | — |
| 9 | 「容器換了」 | box | the box goes to the bin; a new box unfolds | tips out, unfolds | — |
| 10 | 「資料都還在」 | drawer | the new box plugs into the same drawer; the drawer opens: the slips are there; a tick | plug clicks; drawer opens | push to the drawer |
| 11 | 「不過要小心」 | machine | the frame widens: box and drawer both sit inside one machine outline | outline draws | pull back |
| 12 | 「機器壞了」 | machine | a red strike across the machine; box and drawer go grey | hard hit on the word | — |
| 13 | 「不等於有備份」 | board | the board flaps `儲存卷 ≠ 備份` | flap cascade | — |
| 14 | 「交給雲端代管」 | racks | outside the machine, the machine-room racks of episode 1 with a tag `雲端代管` | from the right edge | pan to the racks |
| 15 | 「Aurora、DynamoDB」 | AWS tiles | official icon tiles `Aurora` and `DynamoDB` on the racks, one on each name; the `Vortex 參考` plate | snap in | — |
| 16 | 「還有一個 DocumentDB」 | AWS tile | official icon tile `DocumentDB` lands beside them | snaps in | push to it |
| 17 | 「像 JSON 的文件」 | document | a document card `{ "訂單": "A-13", "品項": "珍珠奶茶" }` slides into the tile's shelf, then another; the `研發術語` tag leaves | slide in | hold |

## Scene S06 — 快取
- group: B
- pad_after: 2.0
- purpose: a cache keeps copies of common answers close by so the database is not asked every time; the idea first, then the name 快取 / Cache; Redis; Valkey on the Vortex diagram
- reads: a helper beside the database → the menu is read tens of thousands of times and rarely changes → asking the database every time is wasteful → copy the answer and keep it at hand → next time take it directly → like prices stuck on the counter → this is called 快取 / cache → Redis → Valkey
- transition_in: the racks slide off; the `菜單` station and the ledger station on one line
- sound: a counter racing; slow footsteps on the long way; a quick snap when the copy answers; pops for the price notes; one flip for the name

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「還常常站著一個幫手」 | small stop | beside the ledger station a small unnamed stop pops on the line, its sign plate showing only `？`; 小單 `curious` | pop | medium |
| 2 | 「被看好幾萬次」 | counter | a counter over the `菜單` station races from `0` to `38,000` | ticks up fast | to 菜單 |
| 3 | 「內容卻很少變」 | menu board | the menu board below it does not change at all (小單 looks from the racing counter to the still board) | — | — |
| 4 | 「每次都跑去資料庫查」 | tokens | request tokens each walk the long line to the ledger and back; a queue forms at `菜單` | tokens travel | widen to the whole line |
| 5 | 「太浪費了」 | tab | a yellow `慢` tab on the line | flap | — |
| 6 | 「先抄一份」 | small board | the menu's answer is copied onto a small board at the unnamed stop | written line by line | to the stop |
| 7 | 「放在手邊」 | small board | the stop with its board slides along the line to sit right next to `菜單` | slides | — |
| 8 | 「下次直接拿」 | tokens | tokens stop at the small board and turn back at once | short hops | — |
| 9 | 「快很多」 | tab | the `慢` tab flips to `快`; the queue clears; 小單 `happy` | flap | widen |
| 10 | 「直接貼在櫃檯上」 | counter | the tea-shop counter: price notes stuck on its front, `珍珠奶茶 $55` `綠茶 $60` | notes slap on | push to the counter |
| 11 | 「這個做法叫快取」 | sign | the ink tag `研發術語` slides in top-left; back at the stop, its blank plate flips to `快取` (the name arrives only now, after the idea) | flip | back to the stop |
| 12 | 「英文是 cache」 | sign | second line: `Cache` | flip | — |
| 13 | 「最有名的軟體叫 Redis」 | chip | row label `常見的`; chip `Redis` at the stop | pop | — |
| 14 | 「Valkey」 | AWS tile | official icon tile `Valkey` lands beside the chip with the small `Vortex 參考` mark; held to the end of the scene; the `研發術語` tag leaves in the last half second | snaps in | hold |

## Scene S07 — 一份清單，整組啟動
- group: C
- pad_after: 1.5
- purpose: one file describes the whole group (containers, images, volumes, dependencies) and one command starts it: Docker Compose
- reads: a lot of things now → who starts before whom → by hand something is missed → one list → its four columns → one command → all start in order → Docker Compose
- transition_in: cut to a wide table of everything so far (group seam: a hard cut)
- sound: scattered clicks; one miss tone; a sheet unrolling; a lever; five lamps rising in order

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「現在東西很多了」 | table | five boxes, setting cards, a key card (a 機密), two drawers, loose on the canvas | on screen at the cut | wide |
| 2 | 「誰要比誰先啟動」 | arrows | `先` arrows between boxes: `資料庫` before `訂單`, `訂單` before `通知` | arrows draw | — |
| 3 | 「一定會漏」 | hand | boxes are started by hand one by one; one drawer is left unplugged and its box goes red | red strike | push to the miss |
| 4 | 「寫成一份清單」 | sheet | a sheet unrolls across the frame | unrolls from the left | to the sheet |
| 5 | 「有哪些容器」 | column 1 | column head `容器` and five rows: `菜單` `訂單` `付款` `通知` `資料庫` | typed on | — |
| 6 | 「各用哪個映像檔」 | column 2 | column head `映像檔`; a version in each row (`v1.2` …) | typed on | — |
| 7 | 「接哪個儲存卷」 | column 3 | column head `儲存卷`; filled for `資料庫` and `訂單` | typed on | — |
| 8 | 「誰依賴誰」 | column 4 | column head `依賴`; small arrows in the rows | typed on | — |
| 9 | 「一個指令」 | lever | a lever on the desk with the plate `一個指令` | from the bottom edge | widen |
| 10 | 「整組一起啟動」 | boxes | the lever is pulled; the boxes start in the right order, lamps green in sequence; the board flaps `全部啟動` | lamp cascade | — |
| 11 | 「Docker Compose」 | chip | the ink tag `研發術語` slides in top-left; the sheet's title: chip `Docker Compose` | pop | push to the sheet's title; hold |

## Scene S08 — 示範：刪掉訂單服務
- group: C
- pad_after: 0.8
- purpose: the demonstration: delete one service's container; the others keep working, the new one is found by name, the order survives in the volume; but one machine means everything stops together
- reads: one command, all green → an order succeeds → delete the 訂單 container → ordering spins, the menu still opens → a new container, new address → found by name → the earlier order is still there → the laptop dies → everything stops
- transition_in: the sheet folds into the control desk; the stage sits inside a laptop outline; badge `示意` (the `研發術語` tag leaves)
- sound: button clicks; the order confirm; a bin thud; a chime when the name is found; a battery drain tone; all lamps off

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「來試試看」 | stage | badge `示意`; the control desk with `啟動` and `刪除`; two phones at left | desk from the bottom edge | wide on the stage |
| 2 | 「全部亮綠燈」 | boxes | five lamps green | cascade | — |
| 3 | 「下一張單」 | phone | on the left phone 小單 goes in | — | to the left phone |
| 4 | 「訂單成立」 | phone, drawer | the phone shows `訂單成立`; an order slip `A-13` drops into the drawer | slip travels to the drawer | widen |
| 5 | 「直接刪掉」 | desk | `刪除` is pressed on `訂單`; the box goes into the bin | tips into the bin | push to 訂單 |
| 6 | 「開始轉圈」 | left phone | the ordering screen spins | — | to the phones |
| 7 | 「菜單照樣打得開」 | right phone | the right phone opens the menu, tag `1 秒` | — | — |
| 8 | 「新的訂單容器啟動了」 | new box | 小單 presses `啟動` on the desk (the button visibly depresses, a clear ring) and a few frames later a new `訂單` box unfolds, landing on the cue | unfolds | back to 訂單 |
| 9 | 「位址換了一個」 | plate | the new box's address plate lands reading `10.0.0.58` (the old `10.0.0.12` may show struck out on the dotted old spot) | flap | — |
| 10 | 「用名字找到它」 | DNS board | `付款` asks the `DNS` board for `訂單`; the row answers `10.0.0.58` and the line reconnects; the left phone's spinner resolves | line draws | widen |
| 11 | 「那剛才那張訂單呢」 | drawer | a `？` over the drawer | from oversize | push to the drawer |
| 12 | 「還在」 | drawer | the drawer opens: slip `A-13` is there | hard hit on the word | — |
| 13 | 「沒有跟著容器走」 | outline | a dotted outline where the old box was; the drawer is plugged into the new box | outline draws dotted | — |
| 14 | 「這台筆電沒電了」 | battery | a battery mark on the laptop outline drains to empty, yellow then red | drains | pull back to the whole laptop |
| 15 | 「整組服務會一起停」 | all | all five lamps go dark at once; both phones show `連不上` | hard hit on the word | — |
| 16 | 「就有這個風險」 | bracket | one bracket around the laptop outline: `同一台機器`; the board flaps `一起停` | bracket draws | hold |

## Scene S09 — 帶走三句話
- group: C
- pad_after: 4.0
- purpose: the episode's names go onto the term card; three lines to keep, one question to ask, and a reason to watch the next episode
- reads: five names onto the card → three takeaways → the question card → one laptop cannot take Friday noon → twenty machines, who decides → the next-episode card
- hold: the next-episode card for the last 2.5 s (end hold; the bed resolves)
- transition_in: the laptop outline shrinks away as the term card rises
- sound: five tile clicks rising; one soft mark per takeaway; slips raining in the teaser; bed resolves on the end card

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「放回圖上」 | term card | the ink tag `研發術語` slides in top-left; the term card rises (unit 3's tiles in place) | rises from the bottom edge | to the card |
| 2 | 「Route 53」 | tile | tile `Route 53` lands in `入口` | snaps in | push to the column |
| 3 | 「Parameter Store」 | tile | tile `Parameter Store` lands in the new column `設定` | snaps in | to the column |
| 4 | 「Secrets Manager」 | tile | tile `Secrets Manager` lands beside it | snaps in | — |
| 5 | 「Valkey」 | tile | tile `Valkey` lands in `資料庫` | snaps in | to the column |
| 6 | 「DocumentDB」 | tile | tile `DocumentDB` lands beside it | snaps in | — |
| 7 | 「又補上五格」 | card | the five new tiles pulse once; the `研發術語` tag leaves | — | pull back to the whole card |
| 8 | 「帶走三句話」 | header | the takeaway card comes in over the term card: `帶走三句話` | mask reveal | — |
| 9 | 「第一」 | line 1 | `用名字找彼此，位址交給 DNS` | reveals as the line begins | — |
| 10 | 「第二」 | line 2 | `設定和機密，放在映像檔外面` | — | — |
| 11 | 「第三」 | line 3 | `容器可以丟，資料放外面；儲存卷≠備份` | — | — |
| 12 | 「可以問研發一句」 | card | the `問研發的一句話` card takes the frame | card turns in / takeaways leave | — |
| 13 | 「哪些資料還在」 | question 1 | `這個服務重啟之後，哪些資料還在？` | typed on | — |
| 14 | 「它的密碼放在哪裡」 | question 2 | `它的密碼放在哪裡？` | typed on | — |
| 15 | 「撐不住週五中午」 | teaser | back at the laptop outline: slips rain onto it faster and faster, the board shows `週五 12:00` | cut | push in |
| 16 | 「二十台機器」 | machines | twenty machine outlines in four rows; a pile of boxes waiting beside them | machines pop in rows | pull back |
| 17 | 「哪個容器放哪一台」 | boxes | boxes hover over the machines with a `？`; one machine goes red and its boxes fall | — | — |
| 18 | 「下一集」 | end card | `下一集` `第 5 集｜Kubernetes 為什麼出現？` (two lines, the `｜` becoming the line break) | wipe | hold to the end |

