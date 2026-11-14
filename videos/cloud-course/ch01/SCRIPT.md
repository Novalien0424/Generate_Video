# 第 1 集｜一個雲端產品，實際由什麼組成？

<!--
Course: 雲端產品是怎麼跑起來的 (COURSE.md). Example: Vortex 茶鋪 (fictional).
EMOTION is the scene baseline. PEAK lines mark the few phrases that get an emotion tag in the
voice batch: `PEAK: tag | exact phrase | return tag`. VISUAL is direction for the storyboard, not
spoken. Numbers are written the way they are read aloud.
-->

## S01 | 三秒鐘
EMOTION: warm
PEAK: curious | 這三秒裡，你的訂單到底去了哪些地方？ | warm
NARRATION:
你在手機上點了一杯珍珠奶茶，按下「送出訂單」。三秒後，畫面跳出四個字：訂單成立。這三秒裡，你的訂單到底去了哪些地方？這一集，我們跟著這張訂單走一趟，把一個雲端產品的樣子畫出來。
VISUAL:
Cold open on the phone: thumb taps 送出訂單, a 3-second counter, 訂單成立. The order ticket「小單」pops out of the phone and looks around: where did it go? Title card.

## S02 | 這門課和Vortex 茶鋪
EMOTION: warm
NARRATION:
這門課一共八集，不用寫程式。我們會一直用同一個例子：一家虛構的手搖飲店，Vortex 茶鋪，還有它的點餐 App。你不用學會怎麼把它做出來，只要看得懂它。之後跟研發討論，你會知道對方在說哪一塊。
VISUAL:
Course map: eight stops, this one lit. Vortex 茶鋪 storefront and its app; label 虛構案例.

## S03 | 前端：你摸得到的那一面
EMOTION: warm
NARRATION:
先從你手上的畫面開始。菜單、按鈕、購物車，這些看得到、摸得到的部分，叫做前端。前端就像茶舖的櫃檯：把菜單給你看，把你點的東西記下來，再往後送。它跑在你自己的手機或瀏覽器裡。不過，櫃檯不做飲料，也不決定價錢。
VISUAL:
Phone UI parts light up as named (菜單、按鈕、購物車) → label 前端. The phone morphs into the shop counter. Counter hands the ticket backwards. "不做飲料、不決定價錢": two small crossed-out icons.

## S03T | 研發術語：前端
EMOTION: warm
NARRATION:
往下走之前，先補幾個研發常掛在嘴邊的詞。前端，英文是 front end。現在做網頁的前端，很少從零開始寫，多半會拿現成的框架來蓋，最常聽到的三個是 React、Vue 和 Angular。手機 App 則分成 iOS 和 Android 兩邊。我們真正的產品 Vortex 也一樣，有網頁版，也有手機 App。所以下次聽到研發說「這個要改 React」，你就知道，他講的是畫面這一邊。
VISUAL:
研發術語 cutaway (added 2026-11-14; TREATMENT.md `## 研發術語`). The film freezes, a bilingual station sign 前端 / Front end, chips for the common frameworks, iOS / Android, a `Vortex 參考` plate (Browser & App), then back to the story.

## S04 | 後端：做決定的人
EMOTION: warm
PEAK: playful | 就算有人把手機上的價錢改成一塊錢 | warm
NARRATION:
訂單送出去之後，接手的是後端。後端像吧台後面的店員，規則都在他那裡：這杯多少錢、這家店現在有沒有營業、珍珠還夠不夠。而且，後端不會直接相信前端送來的東西。就算有人把手機上的價錢改成一塊錢，後端還是會自己重算一次。後端不在你的手機裡，它跑在遠端的電腦上。
VISUAL:
Behind the counter: the bar (後端) with three rule checks ticking (價錢、營業中、庫存). Gag: a sneaky finger edits the price on the phone to $1; the backend stamps 重算 and the real price snaps back. Pull back: the bar sits far from the phone, a network line between them.

## S05 | 資料庫：查得到的帳本
EMOTION: warm
NARRATION:
店員再厲害，也不可能把每一張訂單都記在腦子裡。所以後端會把資料寫進資料庫。資料庫像一本整理得很好的帳本：誰、在哪一家店、點了什麼、付了多少，一筆一筆記下來，之後要查也很快。你隔天打開 App，還看得到昨天的訂單；就算換一支手機登入，也一樣看得到。因為訂單記在資料庫裡。
VISUAL:
The ledger (資料庫): rows write themselves (誰、哪家店、點了什麼、金額). A query pulls one row out instantly. Next day: phone reopens, yesterday's order slides in from the ledger.

## S06 | 儲存空間：放大東西的倉庫
EMOTION: warm
NARRATION:
那菜單上每一杯飲料的照片呢？照片、影片、發票這種比較大的檔案，通常不放資料庫，而是放在另一個地方，叫做儲存空間，你可以把它想成倉庫。帳本裡只記一行字：珍珠奶茶的照片，放在倉庫的哪個位置。要用的時候，再照著位置去拿。
VISUAL:
Warehouse shelves (儲存空間／物件儲存) holding big items: photos, a video, an invoice PDF. The ledger row shows only a short location string pointing to a shelf; an arm fetches the photo from that shelf.

## S07 | 機器在哪裡
EMOTION: warm
PEAK: playful | 雲端不在天上 | warm
NARRATION:
講到這裡，你可能會問：後端、資料庫、倉庫，這些東西到底在哪裡？雲端不在天上，它是別人機房裡的電腦。Vortex 茶鋪不用自己買機器、拉網路、顧冷氣，而是跟雲端廠商租，用多少算多少，不夠再加。還有一件事常被誤會：圖上畫了四個方塊，不代表有四台機器。一開始，後端和資料庫很可能擠在同一台；生意變好之後，同一個後端也可能同時跑好幾份。方塊畫的是分工。機器可以比方塊少，也可以比方塊多。
VISUAL:
Gag: camera tilts up to a fluffy cloud, then the cloud lifts like a lid to reveal racks in a data center (機房). Rent meter: 用多少算多少, a rack slides in when needed. Then the four role boxes: first two squeeze onto one machine; later the backend box multiplies ×3. Caption: 方塊是分工.

## S07T | 研發術語：雲端廠商與後端
EMOTION: warm
NARRATION:
那機器是跟誰租的？出租機器的公司叫雲端廠商，最常聽到三家：AWS、Azure，還有 Google Cloud。我們真正的產品 Vortex，用的是 AWS，所以研發嘴裡的服務名稱，幾乎都是 AWS 的。我們一個一個對回去。先看後端，英文是 back end。後端的程式常用 Java、Go 或 Python 來寫；Vortex 的後端，用的全是 Go。寫好之後要有地方跑。負責跑程式的服務，雲端上統稱運算。Vortex 的架構圖上有三個。EKS 和 ECS，是把程式裝進一個一個的容器裡跑；容器是什麼，第三集會講。Lambda 更省事，平常不佔機器，有事情進來才跑一小段程式。做法不一樣，但它們都是後端跑的地方。
VISUAL:
研發術語 cutaway. Three cloud providers as three machine-room doors; the `Vortex 參考` plate docks on AWS. Then the 後端 station: bilingual sign, language chips, the word 運算 / Compute, and three AWS tiles (EKS, ECS, Lambda) landing in the term card.

## S07U | 研發術語：資料庫與儲存
EMOTION: warm
PEAK: playful | 名字很多，不用背。 | warm
NARRATION:
資料庫，研發常簡稱 DB，分成兩大類。一類是關聯式資料庫，資料像表格一樣排得整整齊齊，常見的有 MySQL 和 PostgreSQL；Vortex 圖上的 Aurora 就屬於這一類。另一類叫 NoSQL，欄位不用先定死，資料再多也容易擴充；AWS 上最有名的是 DynamoDB，Vortex 的使用者、組織和設備資料，主要就記在這裡。至於倉庫，正式的名字是物件儲存：每個檔案整包當成一個物件，貼上一個位址，存進去。AWS 的物件儲存叫 S3，照片、影片這類大檔案，多半放在這裡。名字很多，不用背。只要記得，每個名字都對得回這四個角色。
VISUAL:
Same cutaway continues along the line: the 資料庫 station splits into 關聯式 (a tidy table; MySQL, PostgreSQL; tile Aurora) and NoSQL (loose cards; tile DynamoDB with 使用者／組織／設備); the 儲存空間 station gets 物件儲存 / Object storage and tile S3. Pull back to the term card: every name sits under one of the four roles. Back to the story.

## S08 | 示範：跟著一張訂單走
EMOTION: warm
PEAK: excited | 六個步驟，來回一趟，三秒鐘。 | warm
NARRATION:
好，現在把剛才那三秒鐘放慢來看。為了看清楚，先不管付款。第一步，你按下送出，前端把訂單包成一個請求，透過網路送出去。第二步，請求到了後端，後端先檢查：你是誰、這家店有沒有開。第三步，後端去資料庫查這杯飲料現在的價錢，自己算出總金額。第四步，後端把這張訂單寫進資料庫。寫進去了，才算數。第五步，後端回覆前端：成功，這是你的訂單編號。第六步，前端把畫面換成「訂單成立」。六個步驟，來回一趟，三秒鐘。那飲料的照片呢？它走另一條路：前端拿著後端給的位置，直接去倉庫拿圖，不用再麻煩後端。
VISUAL:
The demonstration (labelled 示意). Full system map, slow motion. 小單 travels the path; each step gets a numbered marker 1–6 that stays on the map, so the finished path is drawn by the end. Then replay at real speed in 3 s. Second path in another colour: phone → warehouse for the photo.

## S09 | 知道路徑，才知道卡在哪
EMOTION: warm
PEAK: confident | 知道路徑，你才說得出「卡在哪一段」 | warm
NARRATION:
畫出這條路有什麼用？想像兩種狀況。第一種，菜單上的照片全部變成灰色的格子，但還是可以下單。照著圖看，問題多半在倉庫那條路，訂單這條路沒事。第二種，照片都在，可是按下送出之後一直轉圈圈。那就要沿著訂單這條路，一段一段往回查。知道路徑，你才說得出「卡在哪一段」。只說一句「App 壞了」，研發很難幫你。
VISUAL:
Same map, two cases side by side in time. Case 1: photo tiles go grey, the photo path flashes as suspect, the order path stays healthy. Case 2: spinner on the phone, the order path lights segment by segment backwards. "App 壞了" speech bubble gets replaced by a pin on one segment.

## S09T | 研發術語：路上的三個名字
EMOTION: warm
NARRATION:
先對兩個英文：剛才的請求，研發說 request；回覆，是 response。這條路上，還有幾個研發常提的名字。照片那條路上，常會多一站 CDN：它把照片、影片先複製到離你比較近的據點，下載就快。AWS 的 CDN 叫 CloudFront。訂單這條路的門口，站著防火牆，把惡意的流量擋在外面；Vortex 的圖上，這一關叫 WAF，是專門保護網站的防火牆。還有登入，研發會說身分驗證。剛才第二步問的「你是誰」，很多產品會交給專門的服務來回答，Vortex 用的是 Cognito。把今天認識的名字排在一起，就是一張簡化的雲端架構圖。空著的格子，後面幾集再補上。
VISUAL:
研發術語 cutaway on a schematic of the two paths: a CDN stop on the photo line (tile CloudFront), a firewall gate on the order line (tile WAF), a login checkpoint asking 你是誰？ (tile Cognito). All of the episode's tiles settle into the term card, titled 簡化的雲端架構圖, with empty slots for later episodes. Back to the story.

## S10 | 帶走三句話
EMOTION: warm
PEAK: curious | 不過，Vortex 茶鋪的生意越來越好，一個後端開始忙不過來了。 | warm
NARRATION:
最後帶走三句話。第一，一個雲端產品大致有四種角色：前端、後端、資料庫、儲存空間。第二，除了前端在你手上，其他的都跑在遠端機房裡租來的電腦上。第三，方塊是分工，跟機器有幾台是兩回事。下次跟研發討論一個功能，可以先問一句：這個操作會經過哪幾段？資料最後存在哪裡？不過，Vortex 茶鋪的生意越來越好，一個後端開始忙不過來了。下一集，我們來看它為什麼要被拆開。
VISUAL:
Three takeaway lines build one at a time. The question to R&D on a card (問研發的一句話). Teaser: order tickets pile up on the single backend until it wobbles; next-episode card: 第 2 集｜為什麼要拆成微服務？
