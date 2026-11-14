> 最新版本為 V2 免費精修版：10:20，1080p30。請見 [V2 檢查結果](revisions/v2/REVIEW.md)。下方保留首版紀錄。

# 成片檢查紀錄

狀態：AI 首版已完成並可試看；技術驗證、完整解碼與評審後修正複查完成。
獨立評審未達全軸 8 分，不宣稱創意品質全面通過；音訊仍需使用者試聽確認。

## 最終交付

- `renders/final.mp4`：1312.146 秒（21:52.146），1920×1080、30 fps、H.264 yuv420p、AAC。
- 九章、41 個原稿畫面、116 個鏡頭、474 條燒錄繁中字幕。
- 另附 `TRANSCRIPT.txt`、`DIALOGUE.txt`、`SUBTITLES.srt`、`CHAPTERS.txt`。
- 檔案 490393680 bytes；SHA-256：
  `01203512740eaba3781930dc58cb0358daa5b5f8cb5d02b87b3a0061813eeaa2`。
- 可重製指令見 `REPRODUCE.md`；原始資料、兩輪舊成片與所有評審包保留。
  所有本次製作工作已結束，沒有待完成的渲染。

## 內容與技術驗證

- 兩段尖括號內文字保持原用語；「幻覺」保留。只移除不發音的 Markdown 符號。
- 八份來源 SHA-256 不變；原對話順序與文字完整（允許排版空白與 Markdown 差異）。
- 116 頁 HTML 的圖片、繁中字型與版面檢查通過，零溢位；全部畫面經十張 contact sheet 目視檢查。
- 字幕依 Edge WordBoundary 的 100 ns 時間碼對齊原稿，正規化文字覆蓋率 100%。
  場景與鏡頭時間連續，各片段逐一核對畫格數，最短鏡頭 2.8 秒。
- 實際最終影片抽取 24 個字幕區，與預期圖層逐像素比較全部通過，最大 RGB MAE 1.2756/255。
  這是抽樣像素檢查，不是全片逐字 OCR 或聽檢。
- 最終影片長 1312.133 秒，音訊長 1312.146 秒；與旁白主檔偏移 0 ms。
- 實測 -14.2 LUFS、-1.6 dBTP；無中段黑場、無單格閃爍。
- FFmpeg 全片解碼退出碼 0，`work/full-decode-final.log` 為空。
- 75 項超過三秒的靜止畫面警告保留：教材與對話的刻意閱讀停留，
  不是解碼錯誤，也不以無意義晃動迴避偵測。
- 實際最終成片的 24 張影格總覽、360 px 手機縮圖及六條動作連續圖已檢視；
  S21、S27、S35、S38 的修正影格另以大圖複查。
- 證據：`work/content-qa.json`、`work/rendered-caption-qa.json`、
  `work/verify-final.log`、`renders/qa/report.json`、`renders/qa/final-pack-r3/`。

## 獨立評審

一次 look 評審、兩次 fresh final 評審；都不是 Fable，訂閱用量讀數無法取得。
各評審只看當輪靜態影格與連續圖，沒有聽音訊或看完整動態影片。

| 項目 | Look 圖像開場 | Final 第一輪 | Final 第二輪 |
|---|---:|---:|---:|
| Hook | 9 | 8 | 7.5 |
| Readability | 8 | 7.2 | 7.7 |
| Motion | 6 | 6.8 | 6.3 |
| Composition / type | 8 | 8.5 | 8.2 |
| Style consistency | 9 | 9 | 8.7 |
| Distinctiveness | 8 | 7.1 | 6.8 |
| Sync / pacing / variety | 5 | 7.4 | 7.0 |
| Accuracy | 9 | 8 | 7.6 |

### Look：零 P0、兩項 P1

20 秒單一標題改成依旁白推進的五個階段；修正藍色頁腳對比。
另加 logo 白底、情境示意標示與留白。採圖像開場及白底教學頁。

### Final 第一輪：零 P0、兩項 P1

- 手機文字太小：對話與字幕改 64 px，縮窄側欄並分短頁。
- 平台能力混淆：客製技能場景改中性「原指令存錄」介面，主標註明不是 Copilot 內建；
  S22／S31 加入平台限制旁白，明示 Delta 範本來自 ChatGPT Work。
- 另放大 S07 一年／三個月標籤，延後 S14 四條件出現時點並保留五段結構說明。

證據在 `renders/qa/final-pack/`；該輪舊成片在 `renders/revisions/round1/`。

### Final 第二輪：零 P0、一項 P1、六項 P2

P1 為 S27 原對話中的電價情境缺乏同頁醒目限定。修正後所有提及電價／能源價格的
原對話頁，主標均顯示「案例假設｜電價與能源背景仍待查證」。
程式斷言確認 S06-01、S27-02、S35-01 全部覆蓋；實際成片 S27 影格及 S35 連續圖複查可見標記。

同時修正容易處理的 P2：
- S21 改為兩組依次呈現的 64 px 前後對照；S38 三層成效改成 64 px 垂直排列。
- S14 四項條件改 2×2 檢核清單，區分不同資訊關係。
- 長對話按實測四行預算分頁，完整括號段不拆頁，保留英文詞組及「會議室」。
- 開場第二鏡改為會議紀錄／投影片圖解，對齊當時旁白，原始要求另於 S02 完整呈現。

第二輪評審在 `renders/qa/final-pack-r2/`；舊成片在 `renders/revisions/round2/`。
`final-pack-r3` 是修正後的自我複查證據，不是第三輪獨立評分。
上述分數不回填、不冒稱修正版所有軸已達 8 分。

## 聲音與保留限制

- 免費線上 Edge TTS 台灣男聲 `zh-TW-YunJheNeural`，速度 -8%；不是離線語音服務。
  不加背景音樂、不拉伸旁白、不重複混入配音。
- 本機快取 Whisper large-v3 抽查七段：S01、S03、S17、S40、S41，以及改寫後的 S22、S31。
  ASR 有句尾誤增詞彙及 HEVC、Copilot、ChatGPT Work 等辨識歧義，
  不能據此斷言實際聲音逐字正確或錯誤。字幕只用原稿與服務時間碼。
- 此環境未做真人／感知式試聽，不能聲稱聲線自然度、口音與每個英文名稱已人工確認。
  正式發布前請使用者試聽全片；認可首版後，才報價討論 ElevenLabs 批次與 USD 上限。
- 動態仍以克制的整層入場與閱讀停留為主，不是完整的逐項語意動畫；
  圖像開場較偏企業課程氣氛，課程專屬記憶點仍有精修空間。
- 原投影片細字用於版本證據對照，不宣稱手機可讀完。S07／S33 少數對照頁約三秒，
  以及 S35 的句尾孤字，仍是節奏／排版的次要限制。
- Copilot 介面依 Microsoft 官方素材重建並標明教學模擬，不是台達租戶實錄。
  原對話中的客製技能與子代理不等於公司 Copilot 預設功能。
- 已使用找到的 ChatGPT Work Delta Visual Explainer v2，未冒稱看過最新 YouTube 影片；
  沒有走「找不到技能」的替代參考路線。
- 無付費 API、無公開發布。本次製作未修改 Claude Code 的技能入口、
  共用執行腳本、設定、hooks、啟動或計費流程；先前 harness 異動另見根目錄進度。

## Drive 交付與清理

依使用者後續要求，影片及四份文字附件已上傳至
[交付資料夾](https://drive.google.com/drive/folders/1loTymBT4xzzJrm1Pweig7g-WIYtA-NTN)。
[影片直接連結](https://drive.google.com/file/d/1zlt7rnvC9DGD869YoXmgFHa3m07k1n-c/view?usp=drivesdk)。

- 原始 490393680-byte 成片超過連接器 100 MiB 上傳限制；不是 Drive 儲存大小限制。
  保留原版，以 libx264 CRF 18／slow 另產生同為 1080p30 的 `renders/final-drive.mp4`。
- 上傳版 104264522 bytes；SHA-256：
  `803370e2e30fab89e849498f7e27df6dbc1cec7765f24cfcfaed436d4fa51d38`。
- 全片影像與原版 SSIM 0.999120；AAC 封包雜湊相同，音訊未重編碼。
  不宣稱重新編碼後的影像位元相同或無損。
- 上傳版完整解碼退出碼 0；1080p30、時長、0 ms 同步、-14.2 LUFS、-1.6 dBTP 通過，
  75 個閱讀停留警告相同，無黑場或單格閃爍。24 張實際影格總覽已目視檢查。
- 五份檔案的 Drive 名稱、大小、父資料夾與網址讀回符合；服務未回傳遠端 checksum，
  不宣稱已對下載內容做 SHA 比對。憑證與 QA 路徑見 `delivery.json`。
- `tidy.json`／`cleanup-plan.json` 列出 168 個不再使用的衍生檔（2438170956 bytes）。
  已詢問確切刪除範圍，尚未收到確認、尚未刪除；保留雙版本成片、來源、旁白／時間軸與 QA。
- 可重複的交付／清理步驟已寫入 Codex pipeline reference；Claude 共用腳本不變。
