# 第 3 集｜Docker 與容器解決什麼問題？

<!--
Course: 雲端產品是怎麼跑起來的 (COURSE.md). Example: Vortex 茶鋪 (fictional); the real product Vortex appears
only as a one-line reference (COURSE.md `## Focus`). R&D terms are written into the scenes from the start.
EMOTION is the scene baseline. PEAK lines: `PEAK: tag | exact phrase | return tag` (several per scene allowed).
Voice direction (user, 2026-11-14): emotional and attention-holding, not exaggerated. VISUAL is direction for
the storyboard, not spoken.
-->

## S01 | 在我電腦上可以跑
EMOTION: warm
PEAK: playful | 「在我電腦上明明可以跑啊。」 | warm
PEAK: curious | 同一份程式，為什麼換一台機器就不行？ | warm
NARRATION:
週一早上，通知服務的新版本要上線。研發在自己的筆電上測過了，一切正常。可是一放到正式的機器上，啟動就失敗。研發盯著螢幕，說出了那句每個研發都說過的話：「在我電腦上明明可以跑啊。」同一份程式，為什麼換一台機器就不行？這一集，我們來看 Docker 和容器在解決什麼問題。
VISUAL:
Cold open: a laptop with a green check, the same program on the server with a red cross; speech mark tagged 研發. Title card.

## S02 | 程式要的不只是程式
EMOTION: warm
PEAK: playful | 少一樣，就做不出同一杯。 | warm
NARRATION:
程式不是丟一個檔案過去就能跑。它還需要一堆別的東西：某個版本的語言、十幾個別人寫好的套件，還有系統裡的一些小工具。這些必需品，研發叫相依套件，dependency。筆電上剛好都有，版本也都對；正式的機器上，可能少了一個，或者版本差了一點點。就像一杯珍珠奶茶，光有茶不夠，還要對的珍珠、對的糖、對的杯子。少一樣，就做不出同一杯。
VISUAL:
The program slip with the things it leans on (language version, packages, tools); the laptop has all, the server misses one. Tea analogy: tea, pearls, sugar, cup. Sign 相依套件 / Dependency.

## S03 | 映像檔：整份封起來
EMOTION: warm
PEAK: confident | 不管送到哪一台機器，打開都是同一份。 | warm
NARRATION:
解法很直接：不要再一樣一樣搬，把程式和它需要的所有東西，一次封成一包。這一包叫映像檔，英文是 image。你可以把它想成一份封好的材料包：茶葉、珍珠、糖，連作法都在裡面。封好之後，內容就不再改。不管送到哪一台機器，打開都是同一份。怎麼封，寫在一張清單上，叫 Dockerfile；照著清單把映像檔做出來，研發說 build。
VISUAL:
Everything goes into one sealed kit: sign 映像檔 / Image. The kit travels to two machines and opens identical. The recipe sheet Dockerfile; the sealing press stamped Build.

## S04 | 容器：正在跑的那一份
EMOTION: warm
PEAK: playful | 所以你會聽到研發說：「把它包成 Docker。」 | warm
NARRATION:
材料包放在架上，還不是一杯飲料。照著它做出來、正在運作的那一份，才叫容器，英文是 container。映像檔封好就不動；容器是活的，會跑、會停，也可以整個丟掉，再做一份新的。容器跟容器之間是隔開的，各用各的，不會互相弄亂。所以研發問「版本是哪一個」，問的是映像檔；問「現在跑了幾份」，問的是容器。負責封裝和啟動的這套工具，最有名的就是 Docker。所以你會聽到研發說：「把它包成 Docker。」
VISUAL:
From the kit on the shelf to a running box on the treadmill (the unit 1 container box): sign 容器 / Container. Running, stopped, discarded, remade. Two boxes with a wall between them. Two questions point at kit vs boxes. Chip Docker.

## S05 | 示範：一個映像檔，兩個容器
EMOTION: warm
PEAK: playful | 現在來搞破壞。 | warm
PEAK: thoughtful | 它壞了。 | curious
PEAK: curious | 可是第二個容器沒事，架上的映像檔也沒事。 | warm
PEAK: optimistic | 容器壞了不用修，換一個就好。 | warm
NARRATION:
來試試看。架上是通知服務的映像檔，版本一點二。用它啟動一個容器，通知開始送出去了。再用同一個映像檔啟動第二個，兩個容器一模一樣，同時在跑。現在來搞破壞。在第一個容器裡，刪掉一個重要的檔案，它壞了。可是第二個容器沒事，架上的映像檔也沒事。把壞掉的丟掉，從映像檔再啟動一個，幾秒鐘，又是全新的一份。容器壞了不用修，換一個就好。
VISUAL:
Demonstration (示意) with a control desk: image 通知服務 v1.2 on the shelf; start container 1, then 2; break a file inside 1 (red strike); 2 and the image untouched; discard 1, start a fresh one in seconds.

## S06 | 跟虛擬機差在哪
EMOTION: warm
PEAK: curious | 都是隔開來跑，差在哪？ | warm
NARRATION:
你可能聽過另一個詞：虛擬機，研發常說 VM。都是隔開來跑，差在哪？虛擬機是在一台機器裡，再隔出好幾台完整的電腦，每一台都有自己的作業系統，所以又大又重，開機要等。容器只帶程式和它需要的東西，作業系統最核心的那一層是大家共用的，所以很小，幾秒就能啟動。虛擬機像各自蓋一間店，水電廚房全部自己來；容器像美食街的攤位，水電共用，各做各的生意。兩個其實常常一起用：先跟雲端租一台虛擬機，再在裡面跑一群容器。AWS 的虛擬機服務，叫 EC2。
VISUAL:
Sign 虛擬機 / Virtual machine・VM. One machine holding three whole computers (each with its own OS layer) vs one shared OS core with small boxes on top. Analogy: three separate shops vs food-court stalls sharing water and power. A rented VM with boxes inside; tile EC2 (AWS, no Vortex mark).

## S07 | 映像倉庫
EMOTION: warm
PEAK: confident | 測試過的，和正式上線的，是不是同一包。 | warm
NARRATION:
映像檔做好了，要放在哪裡，別的機器才拿得到？放在映像倉庫，英文是 registry。研發把映像檔送上去，叫 push；機器要用的時候拉下來，叫 pull。每個映像檔都貼著版本標籤，叫 tag。看標籤，就能核對：測試過的，和正式上線的，是不是同一包。公開的倉庫，最有名的是 Docker Hub；公司自己的映像檔，會放在私有的倉庫。Vortex 的架構圖上，這個角色叫 ECR。
VISUAL:
A warehouse station on the line: sign 映像倉庫 / Registry. Push from the laptop, pull by two machines (test, production), tag v1.2 on the kit, both pull the same tag. Chip Docker Hub; AWS tile ECR with the Vortex mark.

## S08 | 誰來顧這些容器
EMOTION: warm
PEAK: curious | 最後一個問題：這麼多容器，誰來啟動、誰來顧？ | warm
PEAK: confident | 現在可以講清楚了。 | warm
PEAK: optimistic | 圖上的空格，又補上了一格。 | warm
NARRATION:
最後一個問題：這麼多容器，誰來啟動、誰來顧？第一集出現過兩個名字，ECS 和 EKS，現在可以講清楚了。它們都是 AWS 幫你跑容器的服務：你告訴它用哪個映像檔、要跑幾份，它就去倉庫把映像檔拉下來、啟動，壞了再補一份。兩個差在管理的方法：EKS 用的是一套叫 Kubernetes 的系統，那是第五集的主角。Vortex 的圖上，ECR、ECS、EKS 都在，看得出來，Vortex 的後端有用到容器。圖上的空格，又補上了一格。
VISUAL:
Many boxes, nobody tending them; tiles ECS and EKS step forward. An order slip: image + ×3; the service pulls from the registry, starts three, replaces a failed one. EKS gets a Kubernetes tag 第 5 集. The term card: ECR lands in a new column, ECS and EKS light.

## S09 | 帶走三句話
EMOTION: warm
PEAK: confident | 下次研發說新版本上線了，可以問一句：正式環境跑的，和測試過的，是同一個映像檔嗎？ | curious
PEAK: curious | 不過，剛才被丟掉的那個容器，裡面要是有訂單資料呢？而且四個服務各自關在容器裡，要怎麼找到彼此？ | warm
NARRATION:
帶走三句話。第一，映像檔是封好的一整包：程式，加上它需要的所有東西。第二，容器是照著映像檔啟動、正在跑的那一份，壞了就換新的。第三，映像檔放在倉庫裡，版本看標籤。下次研發說新版本上線了，可以問一句：正式環境跑的，和測試過的，是同一個映像檔嗎？不過，剛才被丟掉的那個容器，裡面要是有訂單資料呢？而且四個服務各自關在容器裡，要怎麼找到彼此？下一集，我們讓整組服務一起動起來。
VISUAL:
Takeaway card, question card, teaser (a discarded box with an order slip inside; four boxes that cannot see each other), next-episode card 第 4 集｜多個服務如何共同運作？

