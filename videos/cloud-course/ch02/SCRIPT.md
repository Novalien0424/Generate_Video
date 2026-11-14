# 第 2 集｜為什麼要拆成微服務？

<!--
Course: 雲端產品是怎麼跑起來的 (COURSE.md). Example: Vortex 茶鋪 (fictional).
EMOTION is the scene baseline. PEAK lines: `PEAK: tag | exact phrase | return tag`.
VISUAL is direction for the storyboard, not spoken.
-->

## S01 | 週五中午
EMOTION: warm
PEAK: playful | 奇怪的是，連只是想看看菜單的人，畫面也跟著卡住了。 | warm
NARRATION:
週五中午十二點，Vortex 茶鋪推出買一送一。訂單一下子湧進來，結帳開始變慢。奇怪的是，連只是想看看菜單的人，畫面也跟著卡住了。結帳慢，為什麼菜單也打不開？問題出在上一集的那個後端：它一個人包辦了所有的事。
VISUAL:
Cold open: clock hits 12:00, 買一送一 banner, order tickets flood in. Checkout spinner; then a second phone that only opened the menu also freezes. Zoom into the single backend: one overworked clerk doing four jobs. Title card.

## S02 | 一個大後端
EMOTION: warm
NARRATION:
一開始，把所有功能寫在同一個程式裡，其實很合理。菜單、訂單、付款、通知，全部放在一起，簡單、好懂，上線也只要上一次。這種做法叫單體式架構。可是產品長大之後，麻煩就來了。菜單改一個錯字，整個後端要重新上線。付款那一段忙起來，會把整台機器的力氣吃光，菜單也跟著慢。四個小組改同一份程式，天天互相踩到腳。
VISUAL:
One big block containing four labelled parts (菜單、訂單、付款、通知) → label 單體式架構. Three pains, one at a time: a typo fix in 菜單 forces the whole block to restart; the 付款 part swells and squeezes the others; four hands editing the same block collide.

## S03 | 按責任拆開
EMOTION: warm
NARRATION:
所以很多團隊會把後端按照負責的工作拆開：菜單一個服務、訂單一個服務、付款一個服務、通知一個服務。每個服務只管自己的事，有自己的資料，也可以自己更新。這就是微服務。拆開之後，週五中午可以只幫訂單和付款多加幾份人手，菜單不用動。要改通知的文字，也不必驚動付款。
VISUAL:
The block splits along its seams into four services, each with its own small data store → label 微服務. Friday noon: 訂單 and 付款 each multiply to three copies while 菜單 stays single. A text edit lands on 通知 only; 付款 does not flinch.

## S04 | API：服務之間的窗口
EMOTION: warm
NARRATION:
但是拆開的服務，還是要合作。它們怎麼講話？靠 API。你可以把 API 想成每個服務對外開的窗口，上面貼著規則：你要給我什麼，我會回你什麼。訂單服務不需要知道付款服務裡面怎麼運作，照著窗口的規則問就好。
VISUAL:
Each service grows a service window (API) with a small rule card: 給我：訂單編號、金額 → 回你：成功／失敗. 訂單 passes a slip through 付款's window and gets a stamped reply; the inside of 付款 stays curtained.

## S04T | 研發術語：API 的總窗口
EMOTION: warm
NARRATION:
先對一下英文：前面說的單體，是 monolith；微服務，是 microservices。講到 API，還有幾個詞常跟著出現。現在最常見的 API 寫法叫 REST：用網址指出你要的東西，再說你是要查、要新增，還是要刪。傳回來的資料，多半是一種叫 JSON 的格式，長得像一張填好的表單，一行一個欄位。外面來的請求，通常會先到一個總窗口，再由它轉給對的服務，這個總窗口叫 API Gateway。同一個服務如果開了好幾份，前面還要有人把請求平均分下去，這個角色叫負載平衡器，英文是 load balancer，AWS 的叫 ELB。這兩個名字，我們真正的產品 Vortex，架構圖上都有。
VISUAL:
研發術語 cutaway (added 2026-11-14; TREATMENT.md `## 研發術語`). Bilingual signs for 單體式架構 / Monolith and 微服務 / Microservices; at the service window, chips REST and JSON; one front window for outside requests (API Gateway); a dispatcher dealing requests to three copies of 訂單 (負載平衡器 / Load balancer, tile ELB); both tiles go into the term card. Back to the story.

## S05 | 要等的，和不用等的
EMOTION: warm
PEAK: confident | 需要對方的答案才能繼續的，就要等；只是交代一件事的，可以不用等。 | warm
NARRATION:
服務之間的合作有兩種：有些事要等，有些事不用等。你下單的時候，訂單服務會問付款服務：扣款成功了嗎？在得到答案之前，訂單不能成立，它只能等。這叫同步呼叫。但是發一則通知給你，告訴你訂單收到了，這件事不需要當場做完。訂單服務只要把話留下來，放進一個排隊的地方，就可以先回覆你。這叫非同步，那個排隊的地方叫訊息佇列。怎麼分？需要對方的答案才能繼續的，就要等；只是交代一件事的，可以不用等。
VISUAL:
Two lanes. Top lane 同步呼叫: 訂單 asks 付款 「扣款成功了嗎？」 and stands waiting at the window, clock ticking, until the reply returns. Bottom lane 非同步: 訂單 drops a note into a queue (訊息佇列) drawn as a line of waiting cups, and walks away at once; 通知 picks notes off the queue at its own pace. Rule card at the end.

## S06 | 示範一：讓付款變慢
EMOTION: warm
PEAK: thoughtful, serious | 不過，等待不能沒有上限。 | warm
NARRATION:
我們來試試看。先讓付款服務變慢，本來一秒鐘回答，現在要八秒。結果，下單的人看到的是一直轉的圈圈，因為訂單服務在等付款。但你看菜單，照樣一秒就打開。這就是拆開的好處：慢的只有那一條路。不過，等待不能沒有上限。如果每一張訂單都一直等下去，等的人越積越多，訂單服務自己也會被拖垮。所以要設一個時間上限，叫做逾時。超過五秒還沒回答，就先告訴客人：付款忙碌中，請稍後再試。
VISUAL:
The demonstration (labelled 示意). Control panel with a slider on 付款: 1 秒 → 8 秒. Left phone: 下單 spinner with a rising second counter. Right phone: 菜單 opens in 1 s, again and again. Then waiting orders stack up at 付款's window and 訂單 starts to sag. A timeout marker drops at 5 秒: the waiting order is released with the message 付款忙碌中，請稍後再試.

## S07 | 示範二：讓通知變慢
EMOTION: warm
PEAK: optimistic | 慢歸慢，但沒有人被卡住。 | warm
NARRATION:
再來，讓付款恢復正常，換通知服務變慢。這一次，下單照樣三秒成立。訂單服務把通知放進佇列就走了，根本沒有等它。只是佇列裡的訊息越排越長，你手機上的通知，晚了半分鐘才跳出來。慢歸慢，但沒有人被卡住。
VISUAL:
Slider on 付款 back to 1 秒; slider on 通知 pushed to slow. Order completes in 3 s (訂單成立). The queue of cups grows longer; the phone's notification banner arrives late with a +30 秒 tag. Nobody is waiting at any window.

## S07T | 研發術語：佇列和它的親戚
EMOTION: warm
NARRATION:
這幾個詞，研發多半直接講英文：要等的叫 sync，不用等的叫 async，逾時就是 timeout。剛才的訊息佇列，英文是 message queue；AWS 上最基本的佇列服務叫 SQS。它還有幾個親戚。SNS 像廣播，一則訊息同時發給所有訂閱的人，這種做法叫 pub-sub；手機上的推播，常常就是它送的。SES 專門寄 Email。Kinesis 接的是源源不絕的資料流，研發會說串流，像一大群設備不停送上來的資料。這些名字，Vortex 的圖上都看得到；圖上還有一個 MQ，也是佇列這一家的。還有上一集提過的 Lambda：有訊息進來，它才醒來跑一小段程式，跑完就收工，連機器都不用自己顧。這種做法，研發叫 serverless。
VISUAL:
研發術語 cutaway. Bilingual signs 同步 / Sync, 非同步 / Async, 逾時 / Timeout; the queue of cups gets 訊息佇列 / Message queue and tile SQS; three branch lines: SNS (a loudspeaker, one message to every subscriber, a push banner), SES (an envelope), Kinesis (a ribbon of data from many devices); tile Amazon MQ beside SQS; Lambda as a worker that wakes for a message and goes back to sleep (無伺服器 / Serverless). The tiles fill the term card's 訊息 column. Back to the story.

## S08 | 拆開的代價
EMOTION: warm
PEAK: thoughtful, serious | 所以，服務的數量不是成績單。 | warm
NARRATION:
聽起來很美好，但拆開不是免費的。先說網路。服務之間現在隔著網路，網路會慢、會斷，剛才的逾時就是這樣來的。而且逾時之後，錢到底扣了沒有？這種問題以前不存在，現在要另外設計。再來，要照顧的東西變多了。以前上線一個程式，現在是四個，每一個都要部署、都要有人顧。還有，出問題比較難查。一張訂單經過好幾個服務，要一段一段去追。所以，服務的數量不是成績單。產品還小、團隊也小的時候，一個整理得好的後端，往往更省事。
VISUAL:
Price tag unrolls with three lines, one per cost. 1: the links between services flicker and one drops; a question mark over a payment: 扣了沒？ 2: one deploy button becomes four, each with its own small dashboard. 3: an order's trail winds through the services with a magnifier following it. Then a scoreboard counting services gets crossed out; a tidy single block next to a small team.

## S09 | 帶走三句話
EMOTION: warm
PEAK: playful | 在我電腦上明明可以跑啊。 | warm
NARRATION:
帶走三句話。第一，微服務是把後端按責任拆開，讓每一塊可以各自更新、各自加人手。第二，服務之間靠 API 溝通：需要答案的要等，交代事情的可以排隊。第三，拆開要付代價：網路、維運，還有查問題的難度。下次聽到研發說，這個功能要跨好幾個服務，可以問一句：哪一段是要等的？其中一個慢了，使用者會看到什麼？不過，服務變成四個之後，新的麻煩來了。每一個都要裝到機器上，而且你常常會聽到一句話：在我電腦上明明可以跑啊。下一集，我們來看 Docker。
VISUAL:
Three takeaway lines build one at a time. The question to R&D on a card (問研發的一句話). Teaser: a developer's laptop shows a green check, the server shows a red cross, speech bubble 在我電腦上明明可以跑啊; next-episode card: 第 3 集｜Docker 與容器解決什麼問題？
