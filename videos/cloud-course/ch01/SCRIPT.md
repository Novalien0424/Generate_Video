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

## S10 | 帶走三句話
EMOTION: warm
PEAK: curious | 不過，Vortex 茶鋪的生意越來越好，一個後端開始忙不過來了。 | warm
NARRATION:
最後帶走三句話。第一，一個雲端產品大致有四種角色：前端、後端、資料庫、儲存空間。第二，除了前端在你手上，其他的都跑在遠端機房裡租來的電腦上。第三，方塊是分工，跟機器有幾台是兩回事。下次跟研發討論一個功能，可以先問一句：這個操作會經過哪幾段？資料最後存在哪裡？不過，Vortex 茶鋪的生意越來越好，一個後端開始忙不過來了。下一集，我們來看它為什麼要被拆開。
VISUAL:
Three takeaway lines build one at a time. The question to R&D on a card (問研發的一句話). Teaser: order tickets pile up on the single backend until it wobbles; next-episode card: 第 2 集｜為什麼要拆成微服務？
