---
format: 1920x1080
fps: 30
mode: autonomous
message: 一個雲端產品由前端、後端、資料庫、儲存空間四種角色組成；知道一次操作走過的路，才問得出卡在哪一段
arc: 冷開場（三秒鐘）→ 課程與例子 → 四個角色（前端之後插入研發術語）→ 機器在哪裡 → 研發術語：雲端廠商、後端、資料庫、儲存 → 示範（跟著訂單走）→ 路徑的用處 → 帶走三句話
audience: 需要和研發協作的 Sales Engineer 與 Technical PM（不寫程式）
clock: work/timeline.json (narration); cue times come from work/cues.json, never typed here
groups: A = S01–S03 · T1 = S03T · B = S04–S07 · T2 = S07T–S07U · C = S08–S09 · T3 = S09T · C = S10 (one HyperFrames project per group; T1–T3 are the 研發術語 cutaways added 2026-11-14, C is one project and one render used in two parts)
---

# 第 1 集｜一個雲端產品，實際由什麼組成？ — storyboard and animation map

How to read this: each scene lists its purpose, the order of reads, and a beat table. A cue is a
quote from that scene's NARRATION; the move for that beat finishes as the quoted words begin.
`pad_after` is silent time after the scene's narration, still part of the scene (the picture keeps
moving or holds as described). Words in `code` are on-screen text, exactly as written. The four
places (前端、後端、資料庫、儲存空間) and the character 小單 are drawn in the course look
(TREATMENT.md); this file says what they do.

Recurring elements (shared library): the phone with the Vortex 茶鋪 app · 小單 (the order slip
character) · the four places and the paths between them (the "system map") · label chips · numbered
step markers ①–⑥ · the `示意` badge · the takeaway card · the 問研發的一句話 card · the next-episode card.

## Scene S01 — 三秒鐘
- group: A
- pad_after: 2.2
- purpose: make the viewer want to know where an order goes in three seconds; meet 小單; land the title
- reads: the order on the phone → the tap → three seconds → 訂單成立 → 小單 wonders where it went → the title
- hold: the title card, for the whole pad
- transition_in: none (frame 0 is a finished picture: the phone with the order in the cart)
- sound: tap click; three soft ticks; a bright confirm on 訂單成立; bed enters under the title

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「你在手機上點了一杯珍珠奶茶」 | phone, cart | `珍珠奶茶` ×1 is added: the cart count bumps | on screen from frame 0 | close on the phone |
| 2 | 「按下「送出訂單」」 | `送出訂單` button | is pressed (a finger or cursor in the look's style); a ring spreads in the signal colour | — | — |
| 3 | 「三秒後」 | counter | ticks `1` `2` `3 秒` next to the phone (quick, about 1.2 s in all) | from the phone edge / leaves on beat 4 | — |
| 4 | 「訂單成立」 | phone screen | changes to the confirmation `訂單成立` (the rare accent's moment) | hard change on the word | small punch-in |
| 5 | 「這三秒裡，你的訂單到底去了哪些地方？」 | 小單 | climbs out of the top of the phone and looks left, then right (full-body leans); the dotted, unknown route runs out across the frame and three unnamed stops marked `？` pop along it on 「去了哪些地方」 | from inside the phone | pull back to make room, 小單 kept large |
| 6 | 「跟著這張訂單走一趟」 | 小單 | sets off along the dotted route | — | follows it |
| 7 | 「把一個雲端產品的樣子畫出來」 | title | the route resolves into the title card: `第 1 集` `一個雲端產品，實際由什麼組成？` small `雲端產品是怎麼跑起來的` | mask/line reveal | settles; hold |

## Scene S02 — 這門課和Vortex 茶鋪
- group: A
- pad_after: 0.5
- purpose: tell the viewer how long this is, that no coding is needed, and who Vortex 茶鋪 is
- reads: eight episodes → no code → the shop → its app → "you only need to read it"
- transition_in: the title card's line becomes the course line
- sound: eight light pops; a shop bell when the storefront lands

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「這門課一共八集」 | course line | eight numbered stops appear along one line: `1 產品組成` `2 微服務` `3 容器` `4 多服務協作` `5 Kubernetes` `6 雲與地` `7 發布` `8 上線之後`; stop 1 is lit | stops pop in order along the line / line shrinks to a corner on beat 3 | wide |
| 2 | 「不用寫程式」 | chip | `不用寫程式` lands; a small code-bracket glyph is set aside | from the edge / stays small | — |
| 3 | 「一家虛構的手搖飲店，Vortex 茶鋪」 | storefront | the Vortex 茶鋪 shop front is built, sign `Vortex 茶鋪`, tag `虛構案例` | assembled piece by piece | pushes toward the shop |
| 4 | 「還有它的點餐 App」 | phone | the phone with the app docks next to the shop | slides in from the side | — |
| 5 | 「只要看得懂它」 | shop | the shop's front becomes see-through: inside are four blocks, each holding a faint silhouette of one of the four places to come (counter, bar, ledger, shelves), unnamed | wipe across the facade | — |
| 6 | 「你會知道對方在說哪一塊」 | one inner block | the bar's block lights up (its silhouette turns to full line) while a small speech mark tagged `研發` points at it | — | slight push |

## Scene S03 — 前端：你摸得到的那一面
- group: A
- pad_after: 0.5
- purpose: 前端 is the part you see and touch, it runs on your own device, and it does not make decisions
- reads: menu, button, cart → the word 前端 → the counter analogy → where it runs → what it does not do
- transition_in: push into the phone from S02's last frame
- sound: three soft UI taps on the three parts; pen scratch when the slip is written

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「先從你手上的畫面開始」 | phone | close-up, on the left third of the frame (cropped by the frame) | — | close |
| 2 | 「菜單、按鈕」 | menu list | outlined; a name chip `菜單` lands to the right of the phone, tied to the outline by a short line | outline draws; chip from the right edge | — |
| 3 | 「按鈕」 | button | outlined (ink outline, since the button is tangerine); name chip `按鈕` | — | — |
| 4 | 「購物車」 | cart | outlined; name chip `購物車`. The three chips leave as `前端` lands on beat 5 | — | — |
| 5 | 「叫做前端」 | label | `前端` lands beside the phone in display type | from oversize | — |
| 6 | 「前端就像茶舖的櫃檯」 | counter | the shop counter appears beside the phone; a link shows phone = counter | built in place | widen to hold both |
| 7 | 「把菜單給你看」 | counter menu board | turns to face the viewer | flip | — |
| 8 | 「把你點的東西記下來」 | 小單 | is written on the counter: a slip gets its lines and wakes up as 小單 | drawn line by line | — |
| 9 | 「再往後送」 | 小單 | slides toward the back of the shop, out of the counter area | exits toward the back | — |
| 10 | 「它跑在你自己的手機或瀏覽器裡」 | chip | `跑在：你的手機、瀏覽器` under the label | from the label | — |
| 11 | 「櫃檯不做飲料，也不決定價錢」 | two glyphs | a shaker and a price tag appear over the counter and are handed to the back (the next scene's subject) | — / leave toward the back | follows them a little to set up S04 |

## Scene S03T — 研發術語：前端
- group: T1
- pad_after: 0.6
- purpose: give 前端 its English name, the three framework names a PM will hear, iOS / Android, and one Vortex reference; the story then resumes untouched
- reads: the tag 研發術語 → 前端 = Front end → frameworks are ready-made → React, Vue, Angular → iOS and Android → Vortex has both → what 「這個要改 React」 points at
- transition_in: 研發術語 cutaway (TREATMENT.md `## 研發術語`): the scene's first frame is the plate `assets/plates/before.png` (the story's last frame); a flap wipe takes the frame to the canvas within 8 frames and the tag `研發術語` lands top-left
- transition_out: a flap wipe back to the plate `assets/plates/after.png` (the story's next frame), finished on the scene's last frame
- sound: flap wipe in and out; one flip per sign; three chip pops rising; a soft stamp when the Vortex plate docks

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「往下走之前」 | cutaway | the story frame holds as a plate, then the flap wipe opens the canvas; tag `研發術語` (ink tag, same family as `示意`); the order line runs across the lower third and 小單 walks in on it carrying a blank sign plate | flap wipe / tag from the left edge | wide |
| 2 | 「英文是 front end」 | station sign | 小單 plants the plate: it flips to a two-line station sign, `前端` over `Front end` (the bilingual sign every term in this course gets) | flip | push to the sign |
| 3 | 「很少從零開始寫」 | blank page | an empty web page outline; a pen starts one wobbly line and stops | from the right edge | — |
| 4 | 「現成的框架」 | frame | a ready-made page skeleton (header bar, menu column, three photo slots: the Vortex 茶鋪 menu as a wireframe) drops onto the blank page in one piece; row label `常見的框架` | drops in whole | — |
| 5 | 「最常聽到的三個是 React」 | chip | `React` | pops on the row | — |
| 6 | 「Vue」 | chip | `Vue` | pops | — |
| 7 | 「Angular」 | chip | `Angular` | pops | — |
| 8 | 「手機 App 則分成」 | two phones | two phone outlines side by side, name plates `iOS` and `Android`; the frameworks row slides up to make room | from the bottom edge | widen |
| 9 | 「我們真正的產品 Vortex」 | Vortex reference plate | a plate `Vortex 參考` with the official Vortex by VIVOTEK lockup on plain canvas docks at the right (this plate marks every Vortex reference in the course; it is never the tea shop's sign) | slides in from the right edge | — |
| 10 | 「有網頁版」 | plate row 1 | `網頁版` with the browser client icon | typed on | — |
| 11 | 「也有手機 App」 | plate row 2 | `手機 App` with the mobile client icon; small caption under both: `Browser & App` | typed on | — |
| 12 | 「這個要改 React」 | speech mark | a speech mark tagged `研發` says `這個要改 React`; the `React` chip lights and a short line ties it to the `前端` sign | from the top edge | — |
| 13 | 「他講的是畫面這一邊」 | 小單 | points at the sign, `happy`; the term card peeks in at the bottom with its `前端` column lit (first slot filled: `Browser & App`) | card rises from the bottom edge | pull back |
| 14 | (pad) | cutaway | the flap wipe closes back onto the plate `after.png` | flap wipe | — |

## Scene S04 — 後端：做決定的人
- group: B
- pad_after: 0.5
- purpose: 後端 holds the rules, checks for itself, and lives far from the phone
- reads: the bar → three rules → it does not trust the front → the 一塊錢 gag → it runs elsewhere
- transition_in: arrives behind the counter, continuing S03's move
- sound: three ticks for the rules; a rubber-stamp hit on 重算
- fun: beats 6–7 are this scene's joke; give them room and a real stamp hit

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「接手的是後端」 | the bar | appears; 小單 arrives at it; label `後端` | built in place; label from oversize | on the bar |
| 2 | 「這杯多少錢」 | rule 1 | `價錢 $55` gets a tick | — | — |
| 3 | 「這家店現在有沒有營業」 | rule 2 | `營業中` gets a tick | — | — |
| 4 | 「珍珠還夠不夠」 | rule 3 | `庫存` gets a tick; a pearl jar shows its level | — | — |
| 5 | 「後端不會直接相信前端送來的東西」 | 小單 | is held up and inspected | — | push in |
| 6 | 「把手機上的價錢改成一塊錢」 | phone inset + 小單 | on a small phone inset a sneaky edit turns `$55` into `$1`; 小單's amount now reads `$1` | inset slides in from the phone's side | — |
| 7 | 「後端還是會自己重算一次」 | stamp | `重算` is stamped on 小單; `$1` is struck through and `$55` snaps back | hard hit on the word | small shake |
| 8 | 「後端不在你的手機裡」 | phone and bar | separate to opposite sides of the frame | — | pull back wide |
| 9 | 「它跑在遠端的電腦上」 | network line, machine | a long line draws between them; the bar is seen to sit on a machine; chip `跑在：遠端的電腦` | line draws left to right | hold |

## Scene S05 — 資料庫：查得到的帳本
- group: B
- pad_after: 0.5
- purpose: 資料庫 is the organised record that outlives the phone
- reads: too many slips to remember → written into 資料庫 → four columns → quick lookup → still there tomorrow, on any phone
- transition_in: slips begin to pile up at the bar
- sound: paper flutter; a soft thud per row; page flip for the next day
- fun: beat 1 (the wobbling pile)

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「不可能把每一張訂單都記在腦子裡」 | slips | pile up at the bar until the pile wobbles | drop in one by one, faster | — |
| 2 | 「把資料寫進資料庫」 | the ledger | opens; label `資料庫`; the slips fly in and turn into rows | label from oversize | moves to the ledger |
| 3 | 「誰」 | column 1 | header `誰` lights; the cell fills (`小安`) | — | — |
| 4 | 「在哪一家店」 | column 2 | header `門市`; cell `信義店` | — | — |
| 5 | 「點了什麼」 | column 3 | header `品項`; cell `珍珠奶茶` | — | — |
| 6 | 「付了多少」 | column 4 | header `金額`; cell `$55` | — | — |
| 7 | 「之後要查也很快」 | one row | is found and pulled forward in an instant | snaps out | — |
| 8 | 「隔天打開 App」 | day marker, phone | the day flips `週五` → `週六`; the phone opens `訂單紀錄` | flip | widen to include the phone |
| 9 | 「還看得到昨天的訂單」 | row | travels from the ledger to the phone's list | along a line | — |
| 10 | 「換一支手機登入」 | second phone | a different-coloured phone appears and shows the same order | from the side | — |
| 11 | 「因為訂單記在資料庫裡」 | lines, chip | both phones are tied to the ledger; chip `記在資料庫` | lines draw | hold |

## Scene S06 — 儲存空間：放大東西的倉庫
- group: B
- pad_after: 0.6
- purpose: big files live in storage; the database only keeps where they are
- reads: the photos → big files → they do not fit the ledger → the warehouse → one line in the ledger → fetch by location
- transition_in: from the phone's order list to its menu with photos
- sound: three weights landing; a spring when the ledger spits them out; shelf slide
- fun: beat 3 (the ledger refuses the big files)

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「每一杯飲料的照片呢」 | phone menu | the drink photos pulse; one lifts off the screen | — | on the phone |
| 2 | 「照片、影片、發票」 | three big items | land with weight, each named as spoken, with size tags `2 MB` `80 MB` `300 KB` | drop from above, in order | follows them down |
| 3 | 「通常不放資料庫」 | the ledger | the items try to squeeze in; the ledger bulges and pushes them back out | — | — |
| 4 | 「叫做儲存空間」 | the warehouse | shelves are built; label `儲存空間`, small `物件儲存` | built in place; label from oversize | moves to the warehouse |
| 5 | 「想成倉庫」 | items | are shelved; the photo's shelf gets the tag `A-12` | slide onto shelves | — |
| 6 | 「帳本裡只記一行字」 | ledger row | a row writes itself: `珍珠奶茶｜照片：A-12` | typed | shows ledger and warehouse together |
| 7 | 「照著位置去拿」 | fetch | a dotted line runs from the row to shelf `A-12`; the photo is taken and sent to the phone | line draws, photo travels | hold |

## Scene S07 — 機器在哪裡
- group: B
- pad_after: 0.8
- purpose: the cloud is rented computers in someone else's building; boxes are roles, not a machine count
- reads: where is all this? → not in the sky → a data centre → rent, pay for use, add more → four boxes ≠ four machines → fewer, or more
- transition_in: the three places gather under a `在哪裡？` pin
- sound: a whoosh up to the sky; a lid lift; meter ticks; a rack sliding in
- fun: beats 2–3 are the scene's joke (the cloud lifts like a lid). This is the film's signature move; make it the best three seconds of the scene

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「這些東西到底在哪裡」 | pin | `在哪裡？` hangs over 後端、資料庫、儲存空間 | drops in | wide |
| 2 | 「雲端不在天上」 | a cloud, 小單 | the camera rises to a cloud in the sky with the three places perched on it… 小單 climbs up at the cloud's edge, takes hold of it and lifts it away like a lid (a beat of effort, then it comes up) | — | tilt up, fast |
| 3 | 「別人機房裡的電腦」 | data centre | under the lid: rows of machines in a hall; label `機房` | revealed by the lid | settles |
| 4 | 「不用自己買機器」 | chore 1 | `買機器` is crossed off | chores listed at the side | — |
| 5 | 「拉網路」 | chore 2 | `拉網路` is crossed off | — | — |
| 6 | 「顧冷氣」 | chore 3 | `顧冷氣` is crossed off | — | — |
| 7 | 「跟雲端廠商租」 | tag | a `租用` tag hangs on one machine | swings in | push to that machine |
| 8 | 「用多少算多少」 | meter | a usage meter ticks up and down with the load | — | — |
| 9 | 「不夠再加」 | machine | another machine slides into the row | from the side | — |
| 10 | 「圖上畫了四個方塊，不代表有四台機器」 | four blocks | the four role blocks line up as a diagram: 前端 stays outside the hall on a phone at the left (it never sits on a machine), the other three stand over machines; `＝4 台？` appears across the diagram and is struck | diagram overlays the hall | pull back |
| 11 | 「擠在同一台」 | 後端 + 資料庫 | both blocks squeeze onto one machine | slide together | — |
| 12 | 「同時跑好幾份」 | 後端 | the block becomes three copies on three machines | copies peel off | — |
| 13 | 「方塊畫的是分工」 | chip | `方塊是分工` | from the edge | — |
| 14 | 「可以比方塊少，也可以比方塊多」 | comparison | left: several blocks on one machine, tag `方塊 2・機器 1`; right: one block on several machines, tag `方塊 1・機器 3`; idle machines leave so the two groups stand apart | both sides settle; left tag on 「少」, right tag on 「多」 | hold |

## Scene S07T — 研發術語：雲端廠商與後端
- group: T2
- pad_after: 0.4
- purpose: name who rents out the machines (雲端廠商; AWS, Azure, Google Cloud), say Vortex is on AWS, then give 後端 its English name, common languages, the word 運算 and the three compute names on the Vortex diagram
- reads: who rents out machines → 雲端廠商 → three names → Vortex uses AWS → so the names are AWS names → 後端 = Back end → languages → code needs a place to run → 運算 → EKS, ECS, Lambda → all three are where the back end runs
- transition_in: 研發術語 cutaway (TREATMENT.md `## 研發術語`): the scene's first frame is the plate `assets/plates/before.png` (the story's last frame); a flap wipe takes the frame to the canvas within 8 frames and the tag `研發術語` lands top-left
- transition_out: none: the next scene continues on the same cutaway
- sound: three door-plate flips; a latch when the Vortex plate docks on AWS; one flip per sign; three tile clicks rising

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「那機器是跟誰租的」 | cutaway | plate, then the flap wipe opens the canvas; tag `研發術語`; three shuttered machine-room doors on the line (the 機房 racks of S07 behind each), a hanging sign `出租`; 小單 looks from door to door, `curious` | flap wipe | wide |
| 2 | 「叫雲端廠商」 | station sign | sign `雲端廠商` over `Cloud provider` flips down above the doors | flip | — |
| 3 | 「最常聽到三家」 | door 1 | name plate `AWS` (small `Amazon`) | flip | — |
| 4 | 「Azure」 | door 2 | name plate `Azure` (small `Microsoft`) | flip | — |
| 5 | 「Google Cloud」 | door 3 | name plate `Google Cloud` (small `Google`) | flip | — |
| 6 | 「我們真正的產品 Vortex」 | Vortex reference plate | the `Vortex 參考` plate (official lockup on plain canvas) comes in | from the right edge | — |
| 7 | 「用的是 AWS」 | plate, door 1 | the plate docks beside the `AWS` door; that door's shutter rolls up, the other two doors step back and grey | plate slides / shutter rolls | push toward the AWS door |
| 8 | 「幾乎都是 AWS 的」 | term card | through the door: the term card, large and mostly empty: column headers `前端` `入口` `後端` `資料庫` `儲存` `登入` `訊息`, the `前端` column already holds `Browser & App` (from the first aside), every other slot a faint outline (future-network grey) | revealed as the camera goes through the door | through the door |
| 9 | 「一個一個對回去」 | four station pictures | the four tea-shop station pictures (counter, bar, ledger, shelves) line up on the order line under the card; 小單 sets off toward the bar | pop in order along the line | tracks 小單 |
| 10 | 「英文是 back end」 | station sign | the bar's sign flips to two lines: `後端` over `Back end` | flip | push to the bar station |
| 11 | 「Java、Go 或 Python」 | chips | row label `常用的語言`; chips `Java` `Go` `Python`, one on each word | pop | — |
| 12 | 「用的全是 Go」 | chip, mark | the `Go` chip lights tangerine and the small `Vortex 參考` mark lands beside it (added 2026-11-14: the user confirmed Vortex's back end is written entirely in Go) | mark snaps in | — |
| 13 | 「寫好之後要有地方跑」 | program slip | a slip of code lines (a finished program) hops off the bar and looks for somewhere to stand; 小單 `curious` | — | — |
| 14 | 「雲端上統稱運算」 | sub-sign | `運算` over `Compute` flips down beside the bar; the program slip steps under it | flip | — |
| 15 | 「EKS」 | AWS tile | official icon tile `EKS` lands in the card's `後端` column | snaps into its slot | widen to bar + card column |
| 16 | 「ECS」 | AWS tile | `ECS` | snaps in | — |
| 17 | 「裝進一個一個的容器裡跑」 | program slip | the program slip is packed into a small box (a container); a second identical box follows; both run on a small treadmill under the two tiles | the box closes around the slip | — |
| 18 | 「第三集會講」 | tag | a small tag `第 3 集` hangs from the boxes | from the boxes | — |
| 19 | 「Lambda 更省事」 | AWS tile | official icon tile `Lambda` lands in the same column; under it a small worker asleep on a stool, no treadmill | snaps in | — |
| 20 | 「有事情進來才跑一小段程式」 | worker | a token arrives on the line; the worker wakes, runs a few quick steps, and sits back down asleep | — | — |
| 21 | 「它們都是後端跑的地方」 | bracket | one bracket ties the three tiles to the `後端` sign; the `Vortex 參考` plate sits small beside the column | bracket draws | hold |

## Scene S07U — 研發術語：資料庫與儲存
- group: T2
- pad_after: 1.0
- purpose: 資料庫 = DB, in two families (關聯式: MySQL, PostgreSQL, Aurora; NoSQL: DynamoDB, where Vortex keeps users, organisations and devices); 儲存空間 = 物件儲存, S3; every name maps back to one of the four roles
- reads: DB → two families → relational: a tidy table → MySQL, PostgreSQL → Aurora → NoSQL: fields not fixed, grows easily → DynamoDB → Vortex's user / org / device data → object storage → S3 → big files → do not memorise → four roles
- transition_in: none: continues S07T's cutaway on the same canvas (no plate, no wipe; the tag `研發術語` is already up)
- transition_out: a flap wipe back to the plate `assets/plates/after.png` (the story's next frame), finished on the scene's last frame
- sound: ledger pages flick; a tidy snap when the table aligns; soft drops for the loose cards; tile clicks; crates sliding; a light flap cascade on the card

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「研發常簡稱 DB」 | station sign | 小單 reaches the ledger station; its sign flips to `資料庫` over `Database・DB` | flip | tracks to the ledger station |
| 2 | 「分成兩大類」 | the ledger | opens and its two pages part into two pictures, left and right | splits | push in |
| 3 | 「關聯式資料庫」 | left sub-sign | `關聯式資料庫` over `SQL` | flip | — |
| 4 | 「排得整整齊齊」 | table | loose ledger rows snap into a grid with column heads `誰` `哪家店` `點了什麼` `金額` (the S05 ledger, now with ruled columns) | rows snap to the grid | — |
| 5 | 「MySQL」 | chip | row label `常見的`; chip `MySQL` | pop | — |
| 6 | 「PostgreSQL」 | chip | `PostgreSQL` | pop | — |
| 7 | 「Aurora」 | AWS tile | official icon tile `Aurora` lands in the card's `資料庫` column; small `Vortex 參考` mark | snaps into its slot | — |
| 8 | 「另一類叫 NoSQL」 | right sub-sign | `NoSQL` flips down on the right page | flip | pan to the right page |
| 9 | 「欄位不用先定死」 | loose cards | record cards of different shapes (one with two lines, one with five) drop into an open box; none has to match | drop in | — |
| 10 | 「資料再多也容易擴充」 | boxes | the box becomes a row of identical boxes (replica grammar), cards keep arriving | new boxes slide in from the right edge | widen |
| 11 | 「DynamoDB」 | AWS tile | official icon tile `DynamoDB` lands in the `資料庫` column under `Aurora` | snaps in | — |
| 12 | 「使用者、組織和設備資料」 | three record cards | `使用者` `組織` `設備` slide into the DynamoDB box, each on its word; the `Vortex 參考` plate beside them | from the left | — |
| 13 | 「至於倉庫」 | 小單 | walks on to the shelves station | — | tracks to the shelves |
| 14 | 「正式的名字是物件儲存」 | station sign | the sign flips to `儲存空間` over `物件儲存 Object storage` | flip | — |
| 15 | 「整包當成一個物件」 | parcel | a tea photo is wrapped whole into one parcel (one object); nothing is cut up or put into columns | wraps | — |
| 16 | 「貼上一個位址」 | address label | a label `A-12` is stuck on the parcel (the same shelf tag as S06) and it slides onto the shelf | label slaps on | — |
| 17 | 「AWS 的物件儲存叫 S3」 | AWS tile | official icon tile `S3` lands in the card's `儲存` column | snaps in | — |
| 18 | 「照片、影片這類大檔案」 | crates | a photo crate and a video crate slide onto the shelf beside the tile | slide in | — |
| 19 | 「名字很多，不用背」 | term card, 小單 | the whole card: `後端` holds EKS, ECS, Lambda; `資料庫` holds Aurora, DynamoDB; `儲存` holds S3; 小單 `alarmed` at the wall of names for a beat, then shrugs into `happy` | — | pull back to the whole card |
| 20 | 「每個名字都對得回這四個角色」 | column headers | the headers `前端` `後端` `資料庫` `儲存` light one by one; as each lights, its tea-shop station picture (counter, bar, ledger, shelves) pops in beside that header rail, so every band shows role picture + names | pictures pop beside the rails | hold |
| 21 | (pad) | cutaway | the flap wipe closes back onto the plate `after.png` | flap wipe | — |

## Scene S08 — 示範：跟著一張訂單走
- group: C
- pad_after: 1.0
- purpose: the demonstration: one order, six steps, the path drawn so it can be read back
- reads: slow motion on → steps ① to ⑥, each leaving its marker and a drawn segment → the replay at real speed → the photo's separate path
- transition_in: the whole system map assembles (phone at left, 後端 centre, 資料庫 and 儲存空間 at right); badge `示意`
- sound: a slow-down sweep; one note per step rising in pitch; a stamp on 才算數; the six notes again, fast, on the replay
- fun: the replay (beat 14) is the unit's peak: the narration peaks here too; and 後端 relaxing in beat 19
- note: every numbered marker and drawn segment stays on screen once placed, so the finished path is readable at the end of the scene and is reused in S09

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「把剛才那三秒鐘放慢來看」 | speed control | a dial moves from `1×` to `慢動作`; 小單 waits at the phone | — | wide on the map |
| 2 | 「先不管付款」 | payment glyph | is set aside with the tag `下一集` | — / parks at the frame edge | — |
| 3 | 「第一步」 | marker ① | lands at the phone | drops in | — |
| 4 | 「把訂單包成一個請求」 | 小單 | is wrapped into a parcel labelled `請求` | fold/wrap | push toward the phone |
| 5 | 「透過網路送出去」 | 小單, path | travels the network line to 後端; that segment is drawn in the signal colour | — | follows |
| 6 | 「第二步」 | marker ② | lands at 後端; two checks tick as named (`你是誰` `門市營業中`) | — | — |
| 7 | 「第三步」 | marker ③ | lands between 後端 and 資料庫 | — | — |
| 8 | 「去資料庫查這杯飲料現在的價錢」 | query | a question goes to 資料庫 and `$55` comes back | there and back along the line | — |
| 9 | 「自己算出總金額」 | total | `$55 × 1 = $55` at 後端 | — | — |
| 10 | 「第四步」 | marker ④ | lands at 資料庫; a new row is written | — | toward 資料庫 |
| 11 | 「寫進去了，才算數」 | seal | `已寫入` is stamped on the row | hard hit on 才算數 | small shake |
| 12 | 「第五步」 | marker ⑤ | the reply travels back to the phone carrying `訂單編號 A0421`; that segment is drawn | — | follows back |
| 13 | 「第六步」 | marker ⑥ | at the phone; the screen changes to `訂單成立` | — | — |
| 14 | 「六個步驟，來回一趟，三秒鐘」 | replay | real speed: ① to ⑥ fire in order within these words while a counter runs `0.0` → `3.0 秒` | — | pull back to the whole map |
| 15 | 「飲料的照片呢」 | photo tile | on the phone, a drink photo pulses | — | — |
| 16 | 「它走另一條路」 | second path | starts from the phone in the second line colour | — | — |
| 17 | 「拿著後端給的位置」 | tag | the phone holds a location tag `A-12` | — | — |
| 18 | 「直接去倉庫拿圖」 | second path | runs phone → 儲存空間 and the photo comes back | line draws; photo returns | — |
| 19 | 「不用再麻煩後端」 | 後端 | stays idle and visibly relaxes | — | hold on the finished map with both paths |

## Scene S09 — 知道路徑，才知道卡在哪
- group: C
- pad_after: 0.6
- purpose: the map is a tool: symptoms point to a path, and a path points to a segment
- reads: case one (grey photos, orders fine → the storage path) → case two (endless spinner → walk the order path back) → pin the segment, not "App 壞了"
- transition_in: continues on S08's finished map
- sound: a dull tone for the grey tiles; quiet steps as segments are checked; a pin drop

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「畫出這條路有什麼用」 | the map | both paths glow once | — | wide |
| 2 | 「第一種」 | board | the board flips to `狀況一` (yellow tiles); no separate tag | flap | — |
| 3 | 「照片全部變成灰色的格子」 | phone | the photo tiles turn grey | — | push to the phone |
| 4 | 「但還是可以下單」 | phone | `送出訂單` still works: a small `訂單成立` | — | — |
| 5 | 「問題多半在倉庫那條路」 | photo path | turns dashed with a warning mark near 儲存空間 | — | widen |
| 6 | 「訂單這條路沒事」 | order path | steady, with a tick | — | — |
| 7 | 「第二種」 | board | the board flips to `狀況二` (yellow tiles); the map resets to healthy | flap | — |
| 8 | 「一直轉圈圈」 | phone | a spinner turns on the send button | — | push to the phone |
| 9 | 「一段一段往回查」 | order path | segments are checked one at a time from ⑥ back toward ①, a lens moving along; it stops at one with `？` | — | follows the lens |
| 10 | 「卡在哪一段」 | pin | drops on that segment: `卡在這一段` | drop with settle | — |
| 11 | 「App 壞了」 | speech bubble | a vague `App 壞了` bubble appears, sags, and is replaced by `第 ④ 步沒回應` pointing at the pin | — | hold |

## Scene S09T — 研發術語：路上的三個名字
- group: T3
- pad_after: 1.0
- purpose: three more names along the paths the viewer has just learned: CDN (CloudFront) on the photo path, firewall (WAF) at the door of the order path, authentication (Cognito) behind step ②; then the episode's names as one simplified cloud architecture card
- reads: the two paths → a CDN stop on the photo line → copies near you → CloudFront → a firewall at the door → bad traffic bounced → WAF → login = 身分驗證 → 你是誰 → Cognito → all names on one card → empty slots for later
- transition_in: 研發術語 cutaway (TREATMENT.md `## 研發術語`): the scene's first frame is the plate `assets/plates/before.png` (the story's last frame); a flap wipe takes the frame to the canvas within 8 frames and the tag `研發術語` lands top-left
- transition_out: a flap wipe back to the plate `assets/plates/after.png` (the story's next frame), finished on the scene's last frame
- sound: station chime per new stop; a quick whoosh for the copies; two dull bounces at the firewall; a stamp on the pass; flap cascade when the card fills

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「先對兩個英文」 | cutaway | plate, then the flap wipe opens the canvas; tag `研發術語`; a schematic of the map just used: phone at left, `後端` centre, `資料庫` and `儲存空間` at right, the tangerine order line and the blue photo line already drawn | flap wipe | wide |
| 2 | 「研發說 request」 | station sign | 小單, wrapped as the `請求` parcel at the phone end of the order line, gets a two-line sign: `請求` over `Request` | flip | push to the phone end |
| 3 | 「是 response」 | station sign | on the return stretch of the line, a second sign: `回覆` over `Response`; an arrow runs back to the phone | flip | — |
| 4 | 「這條路上」 | both lines | both lines pulse once along their whole length; 小單 unwraps and looks down the line | — | pull back to the schematic |
| 5 | 「照片那條路上」 | blue line | the photo line lights; the order line dims a little | — | push toward the photo line |
| 6 | 「常會多一站 CDN」 | new stop | a stop pops on the blue line between `儲存空間` and the phone; its sign flips down: `CDN` over `內容傳遞網路` | pop, then flip | — |
| 7 | 「複製到離你比較近的據點」 | photo copies | the tea photo copies itself from the shelves to three small depots along the line; the nearest depot sits right beside the phone | copies fan out along the line | widen |
| 8 | 「下載就快」 | phone | the menu photo on the phone fills at once from the nearest depot (a short hop, not the long line) | — | — |
| 9 | 「CloudFront」 | AWS tile | official icon tile `CloudFront` lands on the CDN stop | snaps in | — |
| 10 | 「訂單這條路的門口」 | tangerine line | the order line lights again; 小單 stands at its start with two other parcels | — | pan to the door of the order line |
| 11 | 「站著防火牆」 | gate | a gate drops across the line in front of `後端`; its sign: `防火牆` over `Firewall` | drops from the top edge | — |
| 12 | 「把惡意的流量擋在外面」 | parcels | two parcels marked with a red cross bounce off the gate (failure red, struck); 小單 walks through | — | — |
| 13 | 「這一關叫 WAF」 | AWS tile | official icon tile `WAF` lands on the gate; small `Vortex 參考` mark | snaps in | — |
| 14 | 「專門保護網站的防火牆」 | gate sign | the gate sign's second line changes from `Firewall` to `Web Application Firewall`, its three initials lighting as they land under the `WAF` tile | retypes | — |
| 15 | 「還有登入」 | checkpoint | a small booth just inside the gate | pops on the line | push in |
| 16 | 「研發會說身分驗證」 | station sign | the booth's sign: `登入` over `身分驗證 Authentication` | flip | — |
| 17 | 「你是誰」 | booth, badge ② | the booth asks `你是誰？`; the tangerine step badge `②` from the demonstration sits on it; 小單 holds up a pass | typed on | — |
| 18 | 「交給專門的服務來回答」 | pass | the pass goes into the booth and comes back stamped | there and back | — |
| 19 | 「Cognito」 | AWS tile | official icon tile `Cognito` lands on the booth; `Vortex 參考` plate beside it | snaps in | — |
| 20 | 「排在一起」 | term card | every tile of the episode flies to its slot on the card: `前端` Browser & App · `入口` CloudFront, WAF · `後端` EKS, ECS, Lambda · `資料庫` Aurora, DynamoDB · `儲存` S3 · `登入` Cognito | tiles travel along short lines | pull back to the whole card |
| 21 | 「簡化的雲端架構圖」 | card title | a title plate flips down over the card: `簡化的雲端架構圖`; small line under it: `Vortex 參考・AWS` | flip | — |
| 22 | 「空著的格子」 | empty slots | the empty slots (one in `前端`, three in `入口`, three in `資料庫`, the whole `訊息` column) pulse once in faint grey; a tag on the `訊息` column: `第 2 集` | — | hold |
| 23 | (pad) | cutaway | the flap wipe closes back onto the plate `after.png` | flap wipe | — |

## Scene S10 — 帶走三句話
- group: C
- pad_after: 4.0
- lead_in: 1.1
- boundary: S09|S10 sits 1.1 s (33 frames) earlier than the narration gives it, at C render frame 2469, so T3 cuts away from the still map before the pull-back; S10 opens on the pull-back and its take starts 1.1 s in
- purpose: three lines to keep, one question to ask, and a reason to watch the next episode
- reads: three takeaways, one at a time → the question card → 後端 overloaded → the next-episode card
- hold: the next-episode card for the last 2.5 s (end hold; the bed resolves)
- transition_in: the map shrinks into the corner as the takeaway card comes in
- sound: one soft mark per takeaway; slips raining in the teaser; bed resolves on the end card

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「最後帶走三句話」 | header | `帶走三句話` | mask reveal | — |
| 2 | 「第一」 | line 1 | `四種角色：前端、後端、資料庫、儲存空間` with the four small place marks on a short line; each mark lights and flips down its name plate (`前端` `後端` `資料庫` `儲存空間`) as its name is spoken | reveals when the line begins | — |
| 3 | 「第二」 | line 2 | `前端在你手上，其他都在遠端機房` | — | — |
| 4 | 「第三」 | line 3 | `方塊是分工，不等於機器數量` | — | — |
| 5 | 「可以先問一句」 | card | `問研發的一句話` card takes the frame | card turns in / takeaways leave | — |
| 6 | 「這個操作會經過哪幾段？」 | question 1 | `這個操作會經過哪幾段？` | typed on | — |
| 7 | 「資料最後存在哪裡？」 | question 2 | `資料最後存在哪裡？` | typed on | — |
| 8 | 「生意越來越好」 | teaser | back at 後端: slips arrive faster and faster | — | cut to 後端 |
| 9 | 「開始忙不過來了」 | 後端 | wobbles under the pile | — | push in |
| 10 | 「下一集」 | end card | `下一集` `第 2 集｜為什麼要拆成微服務？` (set on two lines, the `｜` becoming the line break) | wipe | hold to the end |
