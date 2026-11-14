---
format: 1920x1080
fps: 30
mode: autonomous
message: 微服務把後端按責任拆開；需要答案的呼叫要等，交代事情的可以排隊；拆開要付出網路、維運與追查的代價
arc: 冷開場（週五中午）→ 一個大後端 → 按責任拆開 → API → 研發術語：API Gateway、負載平衡器 → 要等與不用等 → 示範一（付款變慢）→ 示範二（通知變慢）→ 代價 → 帶走三句話
audience: 需要和研發協作的 Sales Engineer 與 Technical PM（不寫程式）
clock: work/timeline.json (narration); cue times come from work/cues.json, never typed here
groups: A = S01–S03 · B = S04 · T1 = S04T · B = S05–S06 · C = S07 · T2 = S07T · C = S08–S09 (one HyperFrames project per group; T1–T2 are the 研發術語 cutaways added 2026-11-14, B and C are each one project and one render used in two parts)
---

# 第 2 集｜為什麼要拆成微服務？ — storyboard and animation map

Read with unit 1's storyboard: same conventions, same shared library (phone, 小單, places, chips,
`示意` badge, takeaway card, 問研發的一句話 card, next-episode card). New recurring elements in this
unit, to be added to the shared library: the four services (菜單服務、訂單服務、付款服務、通知服務), each a
smaller place in the same style as 後端 with its own small data store; a service's window (API)
with a rule card; the message queue, drawn as a line of waiting cups; the demo control panel
(one speed slider per service); the two phones side by side (下單 on the left, 菜單 on the right).

## Scene S01 — 週五中午
- group: A
- pad_after: 2.2
- purpose: the puzzle: checkout is slow, so why is the menu frozen too?
- reads: noon, the promotion → the flood → checkout slows → the menu freezes as well → one backend doing everything → the title
- hold: the title card, for the whole pad
- transition_in: none (frame 0 is a finished picture: the shop at `11:59`, calm, one or two slips)
- sound: a clock tick to noon; a rising rush of paper; the bed drops out when the menu freezes; bed returns under the title
- fun: beat 4 (the innocent menu-browser's phone freezing mid-scroll)

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「週五中午十二點」 | clock | flips `11:59` → `12:00`, day tag `週五` | on screen from frame 0 | on the shop and its 後端 |
| 2 | 「買一送一」 | banner | `買一送一` unfurls over the shop | from the top edge | — |
| 3 | 「訂單一下子湧進來」 | slips | many 小單 pour toward 後端 | from the left, accelerating | pulls back to fit them |
| 4 | 「結帳開始變慢」 | left phone | `結帳中` with a spinner | slides in at the left | — |
| 5 | 「連只是想看看菜單的人」 | right phone | a second phone that is only scrolling `菜單` freezes mid-scroll | slides in at the right | — |
| 6 | 「為什麼菜單也打不開？」 | question | a `？` lands between the two phones | from oversize | — |
| 7 | 「問題出在上一集的那個後端」 | 後端 | both phones' lines are seen to lead to the same single 後端 | lines draw | push to 後端 |
| 8 | 「它一個人包辦了所有的事」 | 後端 | is shown doing four jobs at once, the four job names orbiting it: `菜單` `訂單` `付款` `通知` | — | — |
| 9 | (pad) | title | `第 2 集` `為什麼要拆成微服務？` small `雲端產品是怎麼跑起來的` | 0.3 s after the narration ends; mask/line reveal | settles; hold |

## Scene S02 — 一個大後端
- group: A
- pad_after: 0.5
- purpose: one program is a sensible start, and it hurts in three specific ways once the product grows
- reads: one block with four parts → why that is fine → the name → pain 1 (a typo redeploys everything) → pain 2 (payment eats the machine) → pain 3 (four teams collide)
- transition_in: the four orbiting job names settle into one block
- sound: a calm tone for the tidy block; a restart sound; a strain creak; four overlapping clicks

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「把所有功能寫在同一個程式裡」 | the block | one large block with four labelled compartments | compartments slot in | centred on the block, off-centre composition |
| 2 | 「簡單、好懂」 | chips | `簡單` `好懂` | from the block | — |
| 3 | 「上線也只要上一次」 | launch control | one `上線` control, pressed once | — | — |
| 4 | 「這種做法叫單體式架構」 | label | `單體式架構` | from oversize | — |
| 5 | 「產品長大之後」 | the block | grows; hairline cracks of strain | — | slow pull back |
| 6 | 「菜單改一個錯字」 | 菜單 compartment | one character is corrected (`珍殊` → `珍珠`) | — | push to 菜單 |
| 7 | 「整個後端要重新上線」 | the block | all four compartments go dark and restart together | — | back to the whole block |
| 8 | 「付款那一段忙起來」 | 付款 compartment | swells | — | — |
| 9 | 「把整台機器的力氣吃光」 | machine meter | `機器資源` meter fills to the top | from the side | — |
| 10 | 「菜單也跟著慢」 | 菜單 compartment | is squeezed thin, a small spinner on it | — | — |
| 11 | 「四個小組改同一份程式」 | four hands/cursors | reach into the block from four sides | from the four edges | — |
| 12 | 「天天互相踩到腳」 | cursors | collide in the middle; a small `衝突` mark | — | hold |

## Scene S03 — 按責任拆開
- group: A
- pad_after: 0.6
- purpose: split by responsibility; each service owns its data and changes on its own
- reads: the split into four → own job, own data, own updates → the word 微服務 → scale only what is busy → change one without touching another
- transition_in: the block's cracks become clean seams
- sound: four clean separations; the unit's motif note on 微服務
- fun: the split itself (beat 1–4): make it satisfying

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「菜單一個服務」 | 菜單服務 | separates from the block | slides out along its seam | widen |
| 2 | 「訂單一個服務」 | 訂單服務 | separates | — | — |
| 3 | 「付款一個服務」 | 付款服務 | separates | — | — |
| 4 | 「通知一個服務」 | 通知服務 | separates; the four now stand apart | — | — |
| 5 | 「有自己的資料」 | data stores | a small store appears under each service | drop in under each | — |
| 6 | 「也可以自己更新」 | 通知服務 | restarts alone; the other three stay lit | — | — |
| 7 | 「這就是微服務」 | label | `微服務` | from oversize | — |
| 8 | 「只幫訂單和付款多加幾份人手」 | 訂單服務, 付款服務 | each becomes three copies; day tag `週五 12:00` | copies peel off | pull back |
| 9 | 「菜單不用動」 | 菜單服務 | stays single, with a tick | — | — |
| 10 | 「要改通知的文字」 | 通知服務 | a line of text is edited inside it | — | push to 通知 |
| 11 | 「也不必驚動付款」 | 付款服務 | does not react | — | hold on both |

## Scene S04 — API：服務之間的窗口
- group: B
- pad_after: 0.5
- purpose: an API is a window with posted rules; the inside stays private
- reads: they still have to cooperate → the word API → the window and its rule card → ask by the rules, no need to see inside
- transition_in: the four services move apart, leaving gaps between them
- sound: a shutter opening; a slip passed; a stamp

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「還是要合作」 | 訂單服務, 付款服務 | face each other across a gap | — | on the two |
| 2 | 「它們怎麼講話？」 | gap | a `？` in the gap | from oversize | — |
| 3 | 「靠 API」 | label | `API` replaces the `？` | hard swap | — |
| 4 | 「每個服務對外開的窗口」 | window | a service window opens on 付款服務 | shutter rolls up | push to the window |
| 5 | 「上面貼著規則」 | rule card | is posted beside the window | — | — |
| 6 | 「你要給我什麼」 | rule line 1 | `給我：訂單編號、金額` | typed on | — |
| 7 | 「我會回你什麼」 | rule line 2 | `回你：成功／失敗` | typed on | — |
| 8 | 「不需要知道付款服務裡面怎麼運作」 | 付款服務 | a curtain keeps its inside hidden | — | widen |
| 9 | 「照著窗口的規則問就好」 | slip | 訂單服務 passes a slip through the window and receives it back stamped `成功` | there and back | hold |

## Scene S04T — 研發術語：API 的總窗口
- group: T1
- pad_after: 0.8
- purpose: English names for 單體 and 微服務; the words that travel with API (REST, JSON); the front window every outside request reaches first (API Gateway); the dispatcher in front of several copies (負載平衡器, ELB)
- reads: monolith → microservices → API → REST → JSON → outside requests reach one front window → it forwards them → API Gateway → several copies → someone deals requests evenly → load balancer → ELB → both are on the Vortex diagram
- transition_in: 研發術語 cutaway (TREATMENT.md `## 研發術語`): the scene's first frame is the plate `assets/plates/before.png` (the story's last frame); a flap wipe takes the frame to the canvas within 8 frames and the tag `研發術語` lands top-left
- transition_out: a flap wipe back to the plate `assets/plates/after.png` (the story's next frame), finished on the scene's last frame
- sound: sign flips; a paper slip turning into typed text; three requests arriving; a card-dealing rhythm for the dispatcher; tile clicks

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「先對一下英文」 | cutaway | plate, then the flap wipe opens the canvas; tag `研發術語`; 小單 on the green-and-tangerine lines with two blank sign plates | flap wipe | wide |
| 2 | 「monolith」 | station sign | the one big block (S02's picture, small) with its sign flipping to `單體式架構` over `Monolith` | flip | — |
| 3 | 「microservices」 | station sign | the four small services with their sign flipping to `微服務` over `Microservices` | flip | — |
| 4 | 「講到 API」 | service window | one service window (S04's shutter and rule card) comes to the centre, sign `API` | the two signs slide left; the window arrives from the right | push to the window |
| 5 | 「REST」 | chip | row label `常見的寫法`; chip `REST` pinned on the window's rule card | pop | — |
| 6 | 「用網址指出你要的東西」 | address strip | an address strip rolls out above the window: `/orders/A-12` | unrolls from the left | — |
| 7 | 「要查、要新增，還是要刪」 | verb chips | three verb chips line up before the address, one on each word: `GET 查` `POST 新增` `DELETE 刪`; the strip settles on `GET /orders/A-12` | pop, then two step back | — |
| 8 | 「JSON」 | chip | chip `JSON`; a slip comes back out through the window | pop | — |
| 9 | 「長得像一張填好的表單」 | slip | the slip's lines retype as three rows, like a filled-in form: `"訂單": "A-12"` `"品項": "珍珠奶茶"` `"金額": 55` | retypes line by line | push to the slip |
| 10 | 「外面來的請求」 | three phones | three phones at the left edge each send a wrapped request toward the four service windows | from the left edge | widen to the whole row of services |
| 11 | 「先到一個總窗口」 | front window | one larger window stands in front of the four services; all three requests arrive at it | shutter rolls up | — |
| 12 | 「轉給對的服務」 | front window | sends each request on to a different service window (菜單, 訂單, 付款) | requests fan out along short lines | — |
| 13 | 「API Gateway」 | sign + AWS tile | the front window's sign: `API Gateway` over `API 總窗口`; official icon tile `API Gateway` lands on it | flip, then the tile snaps in | — |
| 14 | 「開了好幾份」 | 訂單服務 | becomes three parallel copies with `×3` on the plate (replica grammar) | copies slide out | push to 訂單 |
| 15 | 「把請求平均分下去」 | dispatcher | a small dispatcher in front of the three copies deals incoming slips one, two, three, one, two, three | — | — |
| 16 | 「負載平衡器」 | station sign | the dispatcher's sign: `負載平衡器` | flip | — |
| 17 | 「load balancer」 | sign line 2 | second line `Load balancer` | typed on | — |
| 18 | 「AWS 的叫 ELB」 | AWS tile | official icon tile `ELB` lands on the dispatcher | snaps in | — |
| 19 | 「我們真正的產品 Vortex」 | Vortex reference plate | the `Vortex 參考` plate (official lockup on plain canvas) comes in beside the term card, which rises with its `入口` column lit | plate from the right edge; card from the bottom edge | pull back |
| 20 | 「架構圖上都有」 | term card | tiles `API Gateway` and `ELB` settle into the `入口` column (beside the faint `CloudFront` and `WAF` from episode 1) | tiles travel along short lines | hold |
| 21 | (pad) | cutaway | the flap wipe closes back onto the plate `after.png` | flap wipe | — |

## Scene S05 — 要等的，和不用等的
- group: B
- pad_after: 0.6
- purpose: the unit's key idea: a call that needs an answer must wait; a hand-off can queue
- reads: two kinds → top lane: ask and wait (同步呼叫) → bottom lane: leave a note and go (非同步, 訊息佇列) → the rule
- transition_in: the frame divides into two lanes
- sound: a ticking wait in the top lane; a light drop and footsteps away in the bottom lane; the motif note on the rule

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「有些事要等，有些事不用等」 | two lanes | top lane tagged `要等`, bottom lane tagged `不用等` | lanes open from the centre line | wide |
| 2 | 「扣款成功了嗎？」 | top lane | 訂單服務 asks 付款服務's window: a slip `扣款成功了嗎？` | slip passes | push to the top lane |
| 3 | 「它只能等」 | 訂單服務 | waits at the window; a small clock ticks; the customer's phone shows a spinner | — | — |
| 4 | 「這叫同步呼叫」 | label | `同步呼叫`; the reply `成功` returns and the phone shows `訂單成立` | label from oversize | — |
| 5 | 「發一則通知給你」 | bottom lane | 通知服務 appears at the far end, with a phone notification as its job | — | move to the bottom lane |
| 6 | 「把話留下來」 | 訂單服務 | writes a note `請通知客人` | — | — |
| 7 | 「放進一個排隊的地方」 | the queue | the note joins a line of waiting cups | drops into the line | — |
| 8 | 「就可以先回覆你」 | 訂單服務 | turns back at once; the phone shows `訂單成立` while the note is still in line | — | — |
| 9 | 「這叫非同步」 | label | `非同步` | from oversize | — |
| 10 | 「叫訊息佇列」 | label | `訊息佇列` under the line of cups; 通知服務 takes the first cup at its own pace | — | — |
| 11 | 「怎麼分？」 | rule card | an empty card comes in over both lanes | card turns in | pull back to both lanes |
| 12 | 「需要對方的答案才能繼續的，就要等」 | rule line 1 | `需要答案 → 要等` | reveals when the line begins | — |
| 13 | 「只是交代一件事的，可以不用等」 | rule line 2 | `交代事情 → 排隊` | — | hold |

## Scene S06 — 示範一：讓付款變慢
- group: B
- pad_after: 0.8
- purpose: the first experiment: slow one service and see exactly who suffers; then why waiting needs a limit
- reads: the control panel → payment 1 s → 8 s → the order spins → the menu is fine → waiting piles up → the limit (逾時) → the message at 5 s
- transition_in: the demo stage assembles: four services with their links, two phones, control panel; badge `示意`
- sound: a slider drag; a slow ticking under the spinner; a quick bright tick each time the menu opens; a rising strain as orders pile up; a clean cut-off at the timeout
- fun: the menu phone happily reopening again and again while the order phone spins (beat 5)

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「我們來試試看」 | demo stage | settles; the panel's four sliders read `1 秒` | — | wide |
| 2 | 「本來一秒鐘回答」 | 付款服務 slider | pulses at `1 秒` | — | push to the panel |
| 3 | 「現在要八秒」 | 付款服務 slider | is dragged to `8 秒`; 付款服務 visibly slows | drag | — |
| 4 | 「一直轉的圈圈」 | left phone (下單) | spinner, with a counter climbing `1` `2` `3`… | — | to the left phone, 訂單服務 waiting at 付款's window in view |
| 5 | 「照樣一秒就打開」 | right phone (菜單) | the menu opens in `1 秒`, and again, and again | — | to the right phone |
| 6 | 「慢的只有那一條路」 | paths | the order→payment path is marked slow; the menu path stays clear | — | pull back to the whole stage |
| 7 | 「等待不能沒有上限」 | — | the picture stills for a beat; the counter is now `8` | — | — |
| 8 | 「等的人越積越多」 | waiting orders | stack up at 付款's window | arrive one after another | push to the window |
| 9 | 「訂單服務自己也會被拖垮」 | 訂單服務 | sags under the stack | — | — |
| 10 | 「叫做逾時」 | label, marker | `逾時`; a limit marker drops onto the waiting clock at `5 秒` | marker drops with a settle | — |
| 11 | 「超過五秒還沒回答」 | waiting orders | each one that reaches `5 秒` is released from the window | — | — |
| 12 | 「付款忙碌中，請稍後再試」 | left phone | shows `付款忙碌中，請稍後再試`; 訂單服務 straightens up | — | to the left phone; hold |

## Scene S07 — 示範二：讓通知變慢
- group: C
- pad_after: 0.8
- purpose: the second experiment: slow a service nobody waits for, and nothing blocks
- reads: payment back to normal → notification slowed → the order still completes in three seconds → the queue grows → the notification arrives late → nobody is stuck
- transition_in: continues on the demo stage; badge `示意`
- sound: slider drags; the order confirm on time; cups lining up; a late notification chime

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「讓付款恢復正常」 | 付款服務 slider | back to `1 秒` | drag | on the panel |
| 2 | 「換通知服務變慢」 | 通知服務 slider | dragged to `慢` (`30 秒`) | drag | — |
| 3 | 「下單照樣三秒成立」 | left phone | `訂單成立` with a `3 秒` mark | — | to the left phone |
| 4 | 「放進佇列就走了」 | 訂單服務 | drops the note into the queue and turns away | — | to the queue |
| 5 | 「根本沒有等它」 | 訂單服務 | already serving the next order | — | — |
| 6 | 「越排越長」 | the queue | the line of cups grows longer | cups join one by one | pull along the line |
| 7 | 「晚了半分鐘才跳出來」 | left phone | the notification banner `訂單已收到` arrives with a `+30 秒` tag | drops from the top of the phone | to the phone |
| 8 | 「慢歸慢，但沒有人被卡住」 | the stage | every window is clear; only the queue is long | — | pull back to the whole stage; hold |

## Scene S07T — 研發術語：佇列和它的親戚
- group: T2
- pad_after: 2.5
- purpose: the English words R&D actually says (sync, async, timeout, message queue), the AWS queue (SQS) and its relatives (SNS, SES, Kinesis, Amazon MQ), and Lambda as serverless
- reads: sync → async → timeout → message queue → SQS → relatives → SNS broadcasts to every subscriber → push → SES sends email → Kinesis takes a stream → they are on the Vortex diagram → MQ → Lambda wakes for a message → sleeps again → nobody tends a machine → serverless
- transition_in: 研發術語 cutaway (TREATMENT.md `## 研發術語`): the scene's first frame is the plate `assets/plates/before.png` (the story's last frame); a flap wipe takes the frame to the canvas within 8 frames and the tag `研發術語` lands top-left
- transition_out: a flap wipe back to the plate `assets/plates/after.png` (the story's next frame), finished on the scene's last frame
- sound: sign flips; a flap for `Timeout`; cups clinking on the queue; one loudspeaker blip into three; an envelope swish; a steady soft ticking for the stream; a tiny yawn-like slide when the worker sleeps

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「研發多半直接講英文」 | cutaway | plate, then the flap wipe opens the canvas; tag `研發術語`; two lanes drawn small (S05's picture): the tangerine waiting lane and the green lane | flap wipe | wide |
| 2 | 「要等的叫 sync」 | station sign | on the waiting lane (小單 `waiting`, small clock): `同步` over `Sync` | flip | — |
| 3 | 「不用等的叫 async」 | station sign | on the green lane: `非同步` over `Async` | flip | — |
| 4 | 「timeout」 | board | the board's yellow tile `逾時` flaps to `Timeout` | flap | — |
| 5 | 「message queue」 | station sign | the line of waiting cups on the green line gets its sign: `訊息佇列` over `Message queue` | flip | push to the queue |
| 6 | 「SQS」 | AWS tile | official icon tile `SQS` lands on the queue's sign | snaps in | — |
| 7 | 「幾個親戚」 | branch lines | three green branch lines sprout from the queue's stop, each ending in an unnamed stop | lines draw | widen |
| 8 | 「SNS 像廣播」 | stop 1 | a loudspeaker; official icon tile `SNS` | pop, tile snaps in | to stop 1 |
| 9 | 「同時發給所有訂閱的人」 | one message | leaves the loudspeaker as three copies that reach three subscribers at the same moment | fans out | — |
| 10 | 「這種做法叫 pub-sub」 | sign | the stop's sign: `發布／訂閱` over `Pub/Sub` | flip | — |
| 11 | 「手機上的推播」 | phone | one subscriber is a phone: the banner `訂單已收到` drops in | drops from the top of the phone | — |
| 12 | 「SES 專門寄 Email」 | stop 2 | an envelope flies off; official icon tile `SES`; second line `寄 Email` | pop, tile snaps in | to stop 2 |
| 13 | 「Kinesis 接的是」 | stop 3 | official icon tile `Kinesis` | pop, tile snaps in | to stop 3 |
| 14 | 「研發會說串流」 | sign | the stop's sign: `串流` over `Streaming` | flip | — |
| 15 | 「一大群設備不停送上來的資料」 | devices | a dozen small devices at the left edge each send dots that merge into one continuous ribbon flowing into the stop | ribbon flows in from the left edge | — |
| 16 | 「Vortex 的圖上都看得到」 | term card | the card rises; tiles `SQS` `SNS` `SES` `Kinesis` settle into the `訊息` column; the `Vortex 參考` plate beside it | tiles travel along short lines | pull back |
| 17 | 「圖上還有一個 MQ」 | AWS tile | official icon tile `Amazon MQ` joins the column next to `SQS`; second line `也是佇列` | snaps in | — |
| 18 | 「上一集提過的 Lambda」 | AWS tile | the `Lambda` tile in the `後端` column lights; under it a small worker asleep on a stool | — | push to the Lambda tile |
| 19 | 「它才醒來」 | worker | a message token arrives on the green line; the worker wakes and runs a short task (a few quick steps on a treadmill) | — | — |
| 20 | 「跑完就收工」 | worker | sits back down, asleep again | — | — |
| 21 | 「連機器都不用自己顧」 | rack | the machine rack under the worker turns into a dotted outline with a tag `AWS 代管` | the solid outline redraws dotted | — |
| 22 | 「serverless」 | station sign | `無伺服器` over `Serverless` flips down over the worker | flip | hold |
| 23 | (pad) | term card | the whole card held for about 1.8 s (the `入口` and `訊息` columns lit, now filled), then the flap wipe closes back onto the plate `after.png` | flap wipe | pull back, then out |

## Scene S08 — 拆開的代價
- group: C
- pad_after: 0.6
- purpose: splitting has three real costs, and the number of services is not a score
- reads: not free → cost 1: the network (and the "was I charged?" question) → cost 2: more to run → cost 3: harder to trace → count is not a score → small product, tidy single backend
- transition_in: a price tag unrolls across the stage
- sound: a paper unroll; a line drop-out crackle; four small switches; quiet steps along the trace; a pencil strike on the scoreboard
- fun: beat 4 (`扣了沒？` hanging over a payment)

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「拆開不是免費的」 | price tag | `代價` tag unrolls with three empty lines | unrolls from the top | — |
| 2 | 「先說網路」 | line 1 | `網路` | — | — |
| 3 | 「網路會慢、會斷」 | links | the links between services flicker; one drops | — | to the links |
| 4 | 「錢到底扣了沒有？」 | payment | a timed-out payment hangs with `扣了沒？` over it | — | push in |
| 5 | 「要照顧的東西變多了」 | line 2 | `維運` | — | back to the tag |
| 6 | 「現在是四個」 | launch controls | one `上線` control becomes four, each with its own small dashboard | split | — |
| 7 | 「出問題比較難查」 | line 3 | `追查` | — | — |
| 8 | 「要一段一段去追」 | trace | one order's trail winds through the services, a lens following it | trail draws | follows the lens |
| 9 | 「服務的數量不是成績單」 | scoreboard | a board reading `服務數量：4` is struck through | board drops in / struck on the word | — |
| 10 | 「一個整理得好的後端」 | tidy block | a neat single block with four tidy compartments, beside a small team | built in place | — |
| 11 | 「往往更省事」 | chip | `小產品、小團隊：先別急著拆` | from the block | hold |

## Scene S09 — 帶走三句話
- group: C
- pad_after: 4.0
- purpose: three lines to keep, one question to ask, and the hook into Docker
- reads: three takeaways → the question card → four services to install → the famous sentence → the next-episode card
- hold: the next-episode card for the last 2.5 s (end hold; the bed resolves)
- transition_in: the stage shrinks into the corner as the takeaway card comes in
- sound: one soft mark per takeaway; a green tick and a red buzz in the teaser; bed resolves on the end card
- fun: beat 10–11 (the laptop's smug green tick against the server's red cross)

| # | cue | element | does | arrives / leaves | camera |
|---|---|---|---|---|---|
| 1 | 「帶走三句話」 | header | `帶走三句話` | mask reveal | — |
| 2 | 「第一」 | line 1 | `按責任拆開：各自更新、各自加人手` | reveals when the line begins | — |
| 3 | 「第二」 | line 2 | `靠 API 溝通：要答案就等，交代事情排隊` | — | — |
| 4 | 「第三」 | line 3 | `代價：網路、維運、追查` | — | — |
| 5 | 「可以問一句」 | card | `問研發的一句話` card takes the frame | card turns in / takeaways leave | — |
| 6 | 「哪一段是要等的？」 | question 1 | `哪一段是要等的？` | typed on | — |
| 7 | 「其中一個慢了，使用者會看到什麼？」 | question 2 | `其中一個慢了，使用者會看到什麼？` | typed on | — |
| 8 | 「新的麻煩來了」 | four services | line up, each needing to be put on a machine | — | cut to the services |
| 9 | 「每一個都要裝到機器上」 | machines | four machines wait below; the services hover, not fitting | — | — |
| 10 | 「在我電腦上明明可以跑啊」 | laptop, server | a developer's laptop shows a green tick; the server shows a red cross; speech bubble `在我電腦上明明可以跑啊` | bubble pops from the laptop | push in |
| 11 | 「下一集」 | end card | `下一集` `第 3 集｜Docker 與容器解決什麼問題？` | wipe | hold to the end |
