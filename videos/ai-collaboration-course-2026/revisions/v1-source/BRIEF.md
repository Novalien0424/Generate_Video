---
title: 用 AI 協作投影片：從一句要求，到能開會的提案
status: delivered-ai-demo
language: zh-TW
engine: html-plates-ffmpeg
workflow: narrated-explainer
flow: automation
storyboard: no
---

# 製作需求與核准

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
