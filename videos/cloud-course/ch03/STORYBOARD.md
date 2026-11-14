---
format: 1920x1080
fps: 30
mode: autonomous
message: 映像檔是封好的一整包，容器是照著它啟動、正在跑的那一份；壞了就換，版本看標籤
arc: 冷開場（在我電腦上可以跑）→ 程式要的不只是程式 → 映像檔 → 容器 → 示範（一個映像檔兩個容器）→ 虛擬機 → 映像倉庫 → ECS／EKS → 帶走三句話
audience: 需要和研發協作的 Sales Engineer 與 Technical PM（不寫程式）
clock: work/timeline.json (narration); cue times come from work/cues.json, never typed here
groups: A = S01–S03 · B = S04–S06 · C = S07–S09 (one HyperFrames project per group)
---

# 第 3 集｜Docker 與容器解決什麼問題？ — storyboard and animation map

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

## Scene S01 — 在我電腦上可以跑
- group: A
- pad_after: 2.2
- purpose: the puzzle of the episode: the same program runs on one machine and fails on another; land the title
- reads: Monday, a new version → works on the laptop → fails on the real machine → the line every developer has said → why? → the title
- hold: the title card, for the whole pad
- transition_in: none (frame 0 is a finished picture: the board, the 通知 station with its bell on the line, 小單 beside it)
- sound: board flaps; a soft tick on the laptop; a dull strike on the failure; bed drops out on the failure and enters under the title

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「週一早上」 | board, 通知 station | the hanging board flaps to `週一 09:00`; a program slip with a tag `新版本` arrives at the 通知 station | board flap; slip from the left edge | medium on the station |
| 2 | 「在自己的筆電上測過了」 | laptop | a laptop opens at the left; the program slip hops onto it and runs (a small belt under it turns); 小單 watches | from the left edge | to the laptop |
| 3 | 「一切正常」 | tick | a green tick and `可以跑` on the laptop | pop | — |
| 4 | 「正式的機器上」 | slip, rack | the slip is carried along the line to a server rack with the plate `正式環境` | travels along the line | follows the slip |
| 5 | 「啟動就失敗」 | rack, board | red strike on the rack, the slip falls flat; the board flaps to `啟動失敗`; 小單 `alarmed` | hard hit on the word | small punch-in |
| 6 | 「研發盯著螢幕」 | speech mark | a speech mark tagged `研發` appears over the laptop, three dots in it | from the top edge | pull back to hold laptop and rack together |
| 7 | 「在我電腦上明明可以跑啊」 | speech mark | the mark fills: `在我電腦上明明可以跑啊。` | typed on | — |
| 8 | 「同一份程式」 | two slips | the same slip twice: on the laptop with a tick, on the rack with a cross; a `？` between them | `？` from oversize | — |
| 9 | 「我們來看 Docker 和容器」 | title | the title card: `第 3 集` `Docker 與容器解決什麼問題？` small `雲端產品是怎麼跑起來的` | mask/line reveal | settles; hold |

## Scene S02 — 程式要的不只是程式
- group: A
- pad_after: 0.5
- purpose: a program needs more than its own file: language version, packages, system tools; name them 相依套件 / dependency
- reads: one file is not enough → three kinds of things it leans on → the name dependency → the laptop has them all → the real machine misses one or differs → the tea analogy
- transition_in: the title card's line becomes the rack's shelf line
- sound: three soft pops for the three needs; a low tone on the missing one

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「丟一個檔案過去」 | program slip | the lone slip is tossed onto an empty rack shelf and lies there, belt still | tossed from the left | close on the shelf |
| 2 | 「還需要一堆別的東西」 | three outlines | three empty outlines appear around the slip | outline draws | — |
| 3 | 「某個版本的語言」 | need 1 | the first outline fills: a chip `Python 3.12` (the language and its version) | pop | — |
| 4 | 「十幾個別人寫好的套件」 | need 2 | the second fills: a stack of small blocks with `套件 ×14` | blocks stack up | — |
| 5 | 「系統裡的一些小工具」 | need 3 | the third fills: a small toolbox `系統工具` | pop | — |
| 6 | 「研發叫相依套件」 | sign | the ink tag `研發術語` slides in top-left; one bracket gathers the three and its sign flips to `相依套件` over `Dependency` | bracket draws; flip | widen a little |
| 7 | 「筆電上剛好都有」 | laptop | the laptop at left: all three present, three small ticks, the slip runs | from the left edge | widen to laptop and rack |
| 8 | 「可能少了一個」 | rack | on the rack the toolbox slot is a dashed outline with a red `缺` | the toolbox drops out | — |
| 9 | 「版本差了一點點」 | rack chip | the rack's language chip flaps to `Python 3.9` on a yellow tile; the slip does not run; the `研發術語` tag leaves | flap | — |
| 10 | 「一杯珍珠奶茶」 | tea | the same picture in tea: a cup's four needs line up `茶` `珍珠` `糖` `杯子` | the rack picture flips into the counter | push to the counter |
| 11 | 「少一樣」 | pearls | the `珍珠` item is taken away | leaves to the top edge | — |
| 12 | 「做不出同一杯」 | cup | the cup comes out wrong: a grey cup with a red strike; 小單 winces | hard hit on the word | hold |

## Scene S03 — 映像檔：整份封起來
- group: A
- pad_after: 1.5
- purpose: the fix: seal the program and everything it needs into one unchanging package, the image; name Dockerfile and build
- reads: seal it all in one → 映像檔 / Image → like a sealed tea kit → never changes after sealing → opens the same everywhere → the recipe sheet Dockerfile → build
- transition_in: the counter turns back into the shelf with the slip and its three needs
- sound: items dropping into a crate; a seal snap; a stamp on build; the confirm tone when both machines run

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「解法很直接」 | 小單, crate | 小單 `happy` pulls an open crate onto the line | from the left edge | medium |
| 2 | 「一次封成一包」 | crate | the slip, `Python 3.12`, the package stack and the toolbox drop into the crate; the lid closes and a seal band wraps it | items drop in one by one, lid snaps | push to the crate |
| 3 | 「這一包叫映像檔」 | sign | the ink tag `研發術語` slides in top-left; the crate's station sign lands: `映像檔` | flip | — |
| 4 | 「英文是 image」 | sign | the sign takes its second line: `Image` | flip | — |
| 5 | 「一份封好的材料包」 | tea kit | beside the crate, a sealed pouch with a window showing tea leaves, pearls, sugar and a small recipe card | from the right edge | widen to both |
| 6 | 「內容就不再改」 | seal | a padlock clicks onto the seal; a hand tries the lid, it stays shut | padlock snaps on | — |
| 7 | 「不管送到哪一台機器」 | copies | copies of the crate travel along two branches, one to the laptop, one to the `正式環境` rack | travel along the lines | pull back to the map |
| 8 | 「打開都是同一份」 | two machines | both open with identical contents and both slips run: two green ticks (the puzzle of S01 answered); the board flaps `可以跑` | lids open together | — |
| 9 | 「寫在一張清單上」 | recipe sheet | a sheet rolls out beside the crate with four lines: `1 基底：Python 3.12` `2 加入：套件` `3 加入：程式` `4 啟動指令` | unrolls, lines type on | push to the sheet |
| 10 | 「叫 Dockerfile」 | sheet title | the sheet's title plate flips down: `Dockerfile` | flip | — |
| 11 | 「研發說 build」 | press | a press comes down on the sheet and a sealed crate drops out; the press's sign: `Build`; the `研發術語` tag leaves | stamp on the word | hold |

## Scene S04 — 容器：正在跑的那一份
- group: B
- pad_after: 1.2
- purpose: an image is the sealed package; a container is one running copy of it: alive, replaceable, isolated; and the word Docker
- reads: a kit on a shelf is not a drink → the running one is the container → image still, container alive → throw away and remake → walls between containers → two questions R&D asks → Docker
- transition_in: cut from S03's last frame to the shelf (group seam: a hard cut)
- sound: a belt starting; a bin thud; a wall dropping; two speech pops

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「材料包放在架上」 | shelf | the sealed crate sits on a shelf, still; beside it an empty cup outline | on screen at the cut | medium on the shelf |
| 2 | 「正在運作的那一份」 | running box | from the crate a box unfolds onto a treadmill (the container box of episode 1): belt running, green lamp | unfolds from the crate | widen to shelf and treadmill |
| 3 | 「才叫容器」 | sign | the ink tag `研發術語` slides in top-left; the box's station sign lands: `容器` | flip | — |
| 4 | 「英文是 container」 | sign | second line: `Container` | flip | — |
| 5 | 「映像檔封好就不動」 | crate | the crate on the shelf: padlock, plate `映像檔 Image`, perfectly still while the belt keeps running | plate flips | — |
| 6 | 「會跑、會停」 | box | the belt stops (lamp grey), then runs again (lamp green) | — | push to the box |
| 7 | 「整個丟掉」 | bin | the box is tipped into a bin | tips over the edge | — |
| 8 | 「再做一份新的」 | new box | an identical box unfolds from the crate onto the treadmill | unfolds | — |
| 9 | 「之間是隔開的」 | wall | a second box runs beside the first; a partition wall drops between them | wall drops from the top edge | widen |
| 10 | 「不會互相弄亂」 | spill | a spill of loose sheets inside one box stops at the wall; the other box is untouched | — | — |
| 11 | 「版本是哪一個」 | speech mark | a speech mark tagged `研發`: `版本是哪一個？`; a pointer runs to the crate's label `v1.2` | from the top edge | to the shelf |
| 12 | 「現在跑了幾份」 | speech mark | second mark: `現在跑了幾份？`; a pointer runs to the boxes and a `×2` plate | from the top edge | to the boxes |
| 13 | 「最有名的就是 Docker」 | chip | row label `最有名的工具`; chip `Docker` between shelf and treadmill | pop | widen to both |
| 14 | 「把它包成 Docker」 | speech mark | third mark tagged `研發`: `把它包成 Docker`; 小單 nods; the `研發術語` tag leaves | typed on | hold |

## Scene S05 — 示範：一個映像檔，兩個容器
- group: B
- pad_after: 0.8
- purpose: the demonstration: one image starts two identical containers; breaking one harms neither the other nor the image; replacing is faster than repairing
- reads: image 通知服務 v1.2 → start one → start a second → both run → break a file in the first → it fails → second fine, image fine → throw away → start a fresh one in seconds → replace, do not repair
- transition_in: the demo stage assembles: shelf with the crate, two empty treadmills, a control desk with `啟動` and `刪除`; badge `示意`
- sound: button clicks; box unfolding; notification chimes; a red strike; bin thud; the confirm tone on the fresh box

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「來試試看」 | stage | badge `示意`; the control desk slides in | desk from the bottom edge | wide on the stage |
| 2 | 「架上是通知服務的映像檔」 | crate | the crate's plate: `通知服務` | flip | — |
| 3 | 「版本一點二」 | label | its label: `v1.2` | flap | — |
| 4 | 「啟動一個容器」 | desk, box 1 | `啟動` is pressed; a box unfolds on treadmill 1, plate `容器 1` | unfolds | — |
| 5 | 「通知開始送出去了」 | green line | notification tokens flow out along the green line to a phone, banner `訂單已收到` | tokens travel | — |
| 6 | 「啟動第二個」 | box 2 | `啟動` again; a second box on treadmill 2, plate `容器 2` | unfolds | — |
| 7 | 「兩個容器一模一樣」 | both | both belts run in step; a `×2` plate | — | — |
| 8 | 「現在來搞破壞」 | 小單 | 小單 `curious` with a raised eraser beside box 1 | hops to box 1 | push to box 1 |
| 9 | 「刪掉一個重要的檔案」 | file | inside box 1 one sheet is struck out in red | red strike | — |
| 10 | 「它壞了」 | box 1 | box 1: red lamp, belt stopped; the board flaps `容器 1 故障` | hard hit on the word | — |
| 11 | 「第二個容器沒事」 | box 2 | box 2 keeps running, a green pulse; its tokens keep flowing | — | to box 2 |
| 12 | 「架上的映像檔也沒事」 | crate | the crate's padlock and `v1.2` label, unchanged | — | to the shelf |
| 13 | 「把壞掉的丟掉」 | desk, bin | `刪除` is pressed; box 1 goes into the bin | tips into the bin | widen |
| 14 | 「從映像檔再啟動一個」 | box 3 | `啟動`; a fresh box unfolds on treadmill 1, plate `容器 3` | unfolds | — |
| 15 | 「幾秒鐘」 | counter | a counter beside it stops at `3 秒` | ticks up | — |
| 16 | 「換一個就好」 | board | the board flaps `壞了就換`; all lamps green; 小單 `happy` | flap cascade | pull back; hold |

## Scene S06 — 跟虛擬機差在哪
- group: B
- pad_after: 1.5
- purpose: a virtual machine carries a whole operating system each; containers share the core and carry only what the program needs; the two are often used together; EC2
- reads: the word VM → what is the difference → VMs: whole computers, each with its own OS, heavy, slow to start → containers: shared core, small, seconds → shops vs food-court stalls → used together → EC2
- transition_in: the demo stage folds away; a second station appears beside the container station
- sound: two sign flips; a heavy thud for the VMs; three quick pops for the boxes

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「另一個詞」 | second station | the ink tag `研發術語` slides in top-left; a second, unnamed station pops on the line beside `容器` | pop | medium |
| 2 | 「研發常說 VM」 | sign | its sign: `虛擬機` over `Virtual machine・VM` | flip | — |
| 3 | 「差在哪」 | frame | a `？` between the two signs; the frame divides into two columns, VM left, container right | divider line draws | wide |
| 4 | 「隔出好幾台完整的電腦」 | left | one rack holding three whole small computers side by side | slide in | — |
| 5 | 「自己的作業系統」 | left layers | under each program a thick layer plate `作業系統`, three times | layers stack | — |
| 6 | 「又大又重」 | left | the rack sags under them; a plate `大` | — | — |
| 7 | 「開機要等」 | left clock | a clock ticks beside `開機中…` | — | — |
| 8 | 「容器只帶程式」 | right | three small boxes, each just the slip and its three needs | pop | — |
| 9 | 「大家共用的」 | right layer | one layer plate under all three: `作業系統核心（共用）` | slides under | — |
| 10 | 「幾秒就能啟動」 | right | the three boxes light one, two, three; a `3 秒` plate | pop cascade | — |
| 11 | 「各自蓋一間店」 | left analogy | the left column becomes three separate shops, each with its own kitchen and its own pipes | flip | push to the left |
| 12 | 「美食街的攤位」 | right analogy | the right column becomes food-court stalls on one shared water-and-power line | flip | pan to the right |
| 13 | 「常常一起用」 | merge | the divider lifts away | divider leaves upward | wide |
| 14 | 「租一台虛擬機」 | VM frame | one large VM frame with the `出租` sign of episode 1's machine rooms | from the right edge | — |
| 15 | 「跑一群容器」 | boxes | five boxes land inside the VM frame and start | drop in | — |
| 16 | 「叫 EC2」 | AWS tile | official icon tile `EC2` lands on the VM frame (no Vortex mark); the `研發術語` tag leaves | snaps in | hold |

## Scene S07 — 映像倉庫
- group: C
- pad_after: 0.5
- purpose: images are kept in and fetched from a registry; push, pull, tag; the tag proves test and production use the same package; Docker Hub; ECR
- reads: where to keep it → 映像倉庫 / Registry → push → pull → tag → tested = released → Docker Hub → private → ECR on the Vortex diagram
- transition_in: cut to the line with the laptop at left and two machines at right (group seam: a hard cut)
- sound: station chime for the warehouse; two whooshes for push and pull; a stamp on 同一包

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「要放在哪裡」 | 小單, crate | 小單 holds the sealed crate, `curious`; two machines far to the right; a `？` | on screen at the cut | wide |
| 2 | 「放在映像倉庫」 | station | the ink tag `研發術語` slides in top-left; a warehouse station pops on the line between the laptop and the machines; sign `映像倉庫` | pop, then flip | push to the warehouse |
| 3 | 「英文是 registry」 | sign | second line: `Registry` | flip | — |
| 4 | 「叫 push」 | crate | the crate travels from the laptop up into the warehouse; an arrow plate `push` on that stretch | travels along the line | follows |
| 5 | 「叫 pull」 | copies | two copies travel from the warehouse down to the two machines; an arrow plate `pull` | travel | widen |
| 6 | 「貼著版本標籤」 | label | a label on the crate in the warehouse: `v1.2` | slaps on | push to the label |
| 7 | 「叫 tag」 | label sign | a small sign on the label: `標籤` over `Tag` | flip | — |
| 8 | 「測試過的」 | machine 1 | machine 1's plate `測試環境`; its crate shows `v1.2` and a tick | flip | to machine 1 |
| 9 | 「和正式上線的」 | machine 2 | machine 2's plate `正式環境`; its crate shows `v1.2` | flip | to machine 2 |
| 10 | 「是同一包」 | equals | an equals sign links the two crates; the board flaps `同一包` | hard hit on the word | widen to both |
| 11 | 「最有名的是 Docker Hub」 | chip | row label `公開的倉庫`; chip `Docker Hub` beside the warehouse | pop | back to the warehouse |
| 12 | 「私有的倉庫」 | locked warehouse | a second warehouse with a lock on its door, label `私有的倉庫` | from the right edge | — |
| 13 | 「這個角色叫 ECR」 | AWS tile | official icon tile `ECR` lands on the locked warehouse; the `Vortex 參考` plate beside it | snaps in | hold |

## Scene S08 — 誰來顧這些容器
- group: C
- pad_after: 2.2
- purpose: ECS and EKS (named in episode 1) are services that run containers for you; EKS is Kubernetes (episode 5); the Vortex diagram's ECR, ECS, EKS; the term card takes ECR
- reads: many containers, who tends them → ECS and EKS → you say which image and how many → it pulls, starts, replaces → EKS = Kubernetes → on the Vortex diagram → the card
- transition_in: the camera pulls back from the warehouse to several machines full of boxes (the `研發術語` tag stays up from S07)
- staging note (after the reviews): b05–b07 play in ONE static framing that holds the `ECS` / `EKS` tiles with the order card, the locked `ECR` warehouse (`私有的倉庫`), the demo machine with its counter, and the bin; crates and the replacement come down the dotted line from the warehouse; on 「壞了」 the box turns red in place and the counter flaps to `2 / 3` on yellow, then back to `3 / 3`; the term card is framed whole (about 0.76) and held about 2 s, the not-yet-taught `設定` header drawn as a faint outline
- sound: a questioning tone; tile clicks; one replace whoosh; flap cascade on the card

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「這麼多容器」 | boxes | a dozen boxes across three machines, a few lamps dark | pull-back reveals them | wide |
| 2 | 「誰來啟動、誰來顧」 | chair | an empty caretaker's chair with a `？` above it | from oversize | — |
| 3 | 「ECS 和 EKS」 | AWS tiles | official icon tiles `ECS` and `EKS` come in and stand by the chair | snap in, one on each name | push to the tiles |
| 4 | 「幫你跑容器的服務」 | sign | a sign over both: `容器服務` over `Container service` | flip | — |
| 5 | 「用哪個映像檔、要跑幾份」 | order card | an order card is handed to `ECS`: `映像檔：通知服務 v1.2` `份數：3` | typed on | — |
| 6 | 「去倉庫把映像檔拉下來」 | pull | a line runs from `ECS` to the `ECR` warehouse and three crates come down to the machines, each unfolding into a running box | travel, unfold | widen |
| 7 | 「壞了再補一份」 | replace | one of the three goes red and is replaced at once; a plate stays at `3 / 3` | tips out, a new one unfolds | — |
| 8 | 「兩個差在管理的方法」 | tiles | the two tiles side by side again | — | push to the tiles |
| 9 | 「Kubernetes」 | tag | under `EKS` a second line `Kubernetes`, and a small tag `第 5 集` | typed on; tag swings in | — |
| 10 | 「ECR、ECS、EKS 都在」 | three tiles | the three tiles in one row with the `Vortex 參考` plate | ECR joins from the warehouse | — |
| 11 | 「有用到容器」 | boxes under the tiles | under the `ECS` and `EKS` tiles a short row of running boxes on treadmills appears (containers), the `Vortex 參考` plate still beside the three tiles until the sentence ends (changed after the review: the earlier picture and wording claimed how Vortex's whole back end runs) | boxes unfold in a quick cascade | hold on tiles + boxes |
| 12 | 「圖上的空格」 | term card | the term card rises (unit 2's tiles in place, a new empty column `映像倉庫` / `Registry`) | rises from the bottom edge | to the card |
| 13 | 「又補上了一格」 | card | tile `ECR` lands in `映像倉庫`; `ECS` and `EKS` light in `後端`; the `研發術語` tag leaves | tile travels along a short line | push to the new column; hold |

## Scene S09 — 帶走三句話
- group: C
- pad_after: 4.0
- purpose: three lines to keep, one question to ask, and a reason to watch the next episode
- reads: three takeaways → the question card → the discarded container had data in it → four containers that cannot find each other → the next-episode card
- hold: the next-episode card for the last 2.5 s (end hold; the bed resolves)
- transition_in: the card shrinks into the corner as the takeaway card comes in
- sound: one soft mark per takeaway; a small alarm on the order slip; bed resolves on the end card

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「帶走三句話」 | header | `帶走三句話` | mask reveal | — |
| 2 | 「第一」 | line 1 | `映像檔：封好的一整包` | reveals as the line begins | — |
| 3 | 「第二」 | line 2 | `容器：正在跑的那一份，壞了就換` | — | — |
| 4 | 「第三」 | line 3 | `映像檔放倉庫，版本看標籤` | — | — |
| 5 | 「可以問一句」 | card | the `問研發的一句話` card takes the frame | card turns in / takeaways leave | — |
| 6 | 「是同一個映像檔嗎」 | question | `正式環境跑的，和測試過的，是同一個映像檔嗎？` | typed on | — |
| 7 | 「剛才被丟掉的那個容器」 | teaser | back at the bin: the discarded box lies in it | cut to the bin | push in |
| 8 | 「要是有訂單資料呢」 | order slip | an order slip `A-13` sticks out of the discarded box; 小單 `alarmed` | slides into view | — |
| 9 | 「要怎麼找到彼此」 | four boxes | four running boxes, each facing a different way, no lines between them | cut | wide |
| 10 | 「下一集」 | end card | `下一集` `第 4 集｜多個服務如何共同運作？` (two lines, the `｜` becoming the line break) | wipe | hold to the end |

