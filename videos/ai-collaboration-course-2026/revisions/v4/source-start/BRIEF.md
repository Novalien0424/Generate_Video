---
title: 用 AI 協作投影片：從一句要求，到能開會的提案
status: delivered-v3-copilot-ui
language: zh-TW
engine: html-plates-ffmpeg
workflow: narrated-explainer
flow: automation
storyboard: no
---

# 製作需求與核准

## V3 對談介面修正（2026-10-22）

使用者指出 V2 對話的 64 px 內文太大，要求真正模擬 Copilot 商務版，
字型與尺寸接近實際介面或稍大。本輪先處理此項：採 Microsoft 官方
`chat-advanced.png` 實際對話視窗作參考，16 px 訊息／14 px 控制項，整體 125% 顯示，
輸出內文 20 px。使用者訊息靠右、AI 回覆在中間欄位、固定底部輸入框、窄側欄。
原對話恢復為完整訊息，非大字分頁卡；按原時間呈現並保留上下文。
V2 旁白、時間、字幕與非對話鏡頭沿用，另存 `work/v3`／`renders/v3`／`revisions/v3`。
介面為官方參考的程式重建，不宣稱登入公司帳戶；客製功能的來源標示保留。

## V2 最新指示（2026-10-22）

使用者審閱首版後要求：字幕為原 64 px 的 70%（44.8 px）、無背景；
移除每頁時間進度條；完整 Prompt／AI 回覆留在畫面，旁白說明改變與原因，
不逐字照念；整體節奏更快，搭配有意義的分步比較與流程動畫。
本輪先完成免費配音精修成片，由使用者看過確認後才考慮 ElevenLabs。
沒有任何付費合成授權。已核准的故事及原始文件持續適用，不另暫停詢問。

V2 使用同一免費 Edge 台灣男聲，合成速率 +15%，不拉伸既有音訊。
長對話保留安靜閱讀時間；主標題提示當頁重點，原文附可暫停閱讀標示。
旁白與畫面稿在 `revisions/v2/`，音訊／時間／圖層在 `work/v2/`，
新版渲染在 `renders/v2/`。下面首版規格與交付紀錄保留供追溯。
原成片與來源不覆寫、不刪除。沿用既有 Drive 目的地，V2 另存新檔。

2026-10-22：使用者已回答六組問題，明確允許直接生成，V11 九章四十一畫面為核准故事。
不另設腳本、分鏡或預覽核准關卡；若改變故事或使用付費服務，才重新詢問。

- 受眾：台達全體員工，不是主管課程。大樓管理室／主管是案例內的報告受眾。
- 內容：僅 `input/source/AI協作思考_V11.md` 為講稿依據，搭配 Slides V1–V7。
  保留「幻覺」和 `< >` 內用語，僅移除不發音的 Markdown 標記；原對話文字、順序不改。
  其他旁白可潤飾並補必要上下文，不添加未確認事實。
- 介面：公司 Microsoft 365 Copilot；依 Microsoft 官方公開截圖製作教學模擬，
  不冒稱公司租戶實錄。客製技能／子代理依環境而異，不是所有 Copilot 帳號內建能力。
- 品牌：已從 ChatGPT Work 讀取 **Delta Visual Explainer v2**，完整包存於
  `input/delta-work-skill/`，保留官方 2026 中英文參考 PPTX、原 logo、色票及字型。
  本次交付影片而非新簡報：依品牌版型改編影片圖文，不改七份教材與原範本。
- 畫面：1920×1080、16:9、30 fps；原投影片的版本差異保留；畫面直接燒錄繁中字幕。
  另存完整旁白 Transcript、SRT、章節索引與原對話文本。
- 聲音：台灣國語男聲，自然沉穩，不快。首版明確選擇免費線上 Edge TTS
  `zh-TW-YunJheNeural`、`rate=-8%`，不是離線服務。無 ElevenLabs／Azure 付費 API。
  不加持續背景音樂，保持長篇教學清晰。聲音為唯一時間基準，不拉伸配音。
- 引擎：HTML/CSS 原生文字與圖解，Chrome/Puppeteer 擷取圖層；FFmpeg 9.0.1
  以固定 30 fps 合成動畫、字幕與音訊。使用既有環境，不升級共用工具鏈。
- 保留公司資料原始檔；不改 Claude Code 技能、設定、hooks、計費或啟動流程。
- Fable 不可用；依 pipeline 做自我檢查及獨立靜態畫面評審，不聲稱 Fable 已審。

## 來源與目的地

八份原樣副本及雜湊見 `source-manifest.json`。舊版 MD 不使用、不刪雲端原件。
[已建立的製作資料夾](https://drive.google.com/drive/folders/1fng3wivfMyn60CRaQGDujjy04-RHqBT7)。
後續依使用者要求，將 1080p 上傳版及全文／字幕／原對話／章節存入
[Drive 交付資料夾](https://drive.google.com/drive/folders/1loTymBT4xzzJrm1Pweig7g-WIYtA-NTN)。
完成檔名、大小、父資料夾與連結讀回；詳細憑證見 `delivery.json`。未變更分享權限。
原始本機成片保留；上傳版因連接器 100 MiB 傳輸上限重新編碼影像，音訊原樣複製。

## 時間與重製

`SCRIPT.md` → `work/vo/` → `work/narration.wav` + `work/scenes.json` →
`work/shots.json` → `renders/raw.mp4` → `renders/final.mp4`。
旁白服務的 WordBoundary 建立字幕時間；轉畫格只進行一次，禁止反向調整旁白速度。
原稿中的指定頁面與對話依序呈現；長對話分頁，細節可暫停閱讀。

## Look 選擇與修訂

獨立評審選 image 開場＋white 教學頁。原 20 秒純標題測試在動作／節奏低於 8 分，
未冒稱通過；正式開場改為提問 → 日常工作 → 七版本 → 協作流程 → 公司工具，
依旁白詞句切換。原 logo 加白底，情境示意移開頁碼並放大；藍頁頁腳改白。

## 首版交付

2026-10-22：完成 21:52.146、1080p30、台灣男聲與繁中燒錄字幕的 AI 首版。
九章、41 場景、116 鏡頭、474 條字幕；全文、SRT、章節及可重製資料另外保存。
技術驗證、全片解碼、24 處實際字幕抽查及評審後畫面複查完成，沒有未完成工作。
成片在 `renders/final.mp4`；完整結果與保留限制見 `REVIEW.md`。
兩輪獨立 final 評審未達全軸 8 分，動態節奏仍有精修空間，不宣稱全面創意通過。
尚未取得使用者的聲音試聽認可；未使用付費 API，未公開發布新成片。
Drive 上傳已完成；清理範圍見 `cleanup-plan.json`，刪除舊渲染需等待該清單的確認。

## V2 完成交付

2026-10-22：免費精修版已完成，10:20、1080p30；114 鏡頭、297 條透明 44.8 px 字幕。
同資料夾另存 [V2 影片](https://drive.google.com/file/d/1DZpe8eNUokSlWW_oTcZboH5d_3q0HRfq/view?usp=drivesdk)，
四份附件名稱加 V2_，原五份交付檔保留。證據、評分與收據在 `revisions/v2/`。
免費版可供使用者試看；自然度仍待使用者試聽，ElevenLabs 未啟用。

## V3 完成交付

2026-10-22：Copilot商務介面修正已交付。38個對談鏡頭改為20px桌面訊息與完整對話，旁白、字幕、其他影片內容沿用V2。完整片與37秒預覽已上傳原Drive資料夾並讀回驗證。憑證、來源、重製與QA在 revisions/v3/。
