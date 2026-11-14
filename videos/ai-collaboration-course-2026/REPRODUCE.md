> 最新版本為 V2 免費精修版：10:20，1080p30。請見 [V2 重製指令](revisions/v2/REPRODUCE.md)。下方保留首版紀錄。

# 重製與交付範圍

從 repository 根目錄執行；不要啟動 Claude 的安裝器、計費包裝或更新共用環境。
來源 `input/`、字型與原始 PPTX 保留不動。Python 3.12.13、FFmpeg 9.0.1、
Chrome 155.0.8059.86、puppeteer-core 25.15.0（現有 smoke 依賴）、
edge-tts 7.3.1、Pillow 12.3.0；沒有在製片中升級。
Bold 字型以原樣副本保留在 `input/references/`，附 Noto OFL；與原先載入的字型
SHA-256 相同。重製時不依賴作者帳號的字型路徑。

```sh
P=videos/ai-collaboration-course-2026
PY=.venv-mv/bin/python
$PY "$P/produce.py" prepare
caffeinate -i "$PY" -u "$P/produce.py" voice
$PY "$P/produce.py" timing
$PY "$P/produce.py" caption-images
caffeinate -i "$PY" "$P/produce.py" slides-hd
$PY "$P/visuals.py" shots
caffeinate -i node "$P/capture.mjs" shots
$PY "$P/qa.py" content-check
caffeinate -i "$PY" -u "$P/render.py" shots
caffeinate -i "$PY" "$P/render.py" burn
caffeinate -i "$PY" skills/opus-video-pipeline/scripts/compose.py \
  --video "$P/renders/raw.mp4" --voice "$P/work/narration.wav" \
  --out "$P/renders/final.mp4" --offset 0 --tp -1.5
caffeinate -i "$PY" skills/opus-video-pipeline/scripts/verify.py \
  --final "$P/renders/final.mp4" --expect-size 1920x1080 --expect-fps 30 \
  --max-frames 24 --frame-width 960 --tp -1.5 --timeline "$P/work/qa-timeline.json"
ffmpeg -v error -i "$P/renders/final.mp4" -f null -
$PY "$P/qa.py" subtitle-check
$PY "$P/qa.py" final-pack --pack final-pack-r3
```

`voice` 使用免費線上服務，會傳送講稿文字；快取依文字、發音、聲音和速度雜湊，
重跑不重送未改的段落。沒有付費 provider 備援。HVAC／HEVC 以字母分隔送入
語音服務，顯示文字仍原樣；任何新聲音都要重新建立時間，不可拉伸舊配音。

字幕用原繁中稿件與真實 WordBoundary 對齊，不採 ASR 文字。原生 FFmpeg 無 libass，
本片以透明 PNG 字幕時間軸疊加，避免更動全機 FFmpeg。背景／文字圖層分離，
0.34 秒 cubic ease-out 入場，之後保持教學可讀性。原教材頁面不作變形或生成重繪。
`work/shots.json` 所有起訖只量化一次；各片段輸出逐一驗證畫格數。

個別視覺修復後可 `node "$P/capture.mjs" shots S22- S31-`，只重擷取符合前綴者。
`render.py shots` 依圖層與時長快取，只重算變更鏡頭。不得把仍在工作的程序當成完成。
不同修訂的評審包分目錄保留，時間改變時不要混入舊截圖。前兩次成片在 `renders/revisions/round1/`、
`renders/revisions/round2/`；`final-pack-r3` 是評審後修正的自我複查證據，不是第三輪獨立評分。
`subtitle-check` 抽取 24 個實際成片字幕區，比對來源字幕圖層；不是宣稱全片逐字 OCR。

## 檔案

- `renders/final.mp4`：含台灣男聲及燒錄字幕的第一版。
- `TRANSCRIPT.txt`、`SUBTITLES.srt`、`DIALOGUE.txt`、`CHAPTERS.txt`：全文、字幕、原對話與章節。
- `SCRIPT.md`、`FACTS.md`、`STORYBOARD.md`、`work/scenes.json`、`work/shots.json`：可接續製作資料。
- `renders/qa/`、`work/content-qa.json`、`work/audio-asr.json`：實際 QA 證據，限制見 `REVIEW.md`。

如改用 ElevenLabs：先由使用者聽過並認可此版，再報出字數、指定聲音、批次與 USD 上限。
本次沒有付費服務授權、沒有發布、沒有更改原 Drive 素材或 Claude Code 工作流。

## Drive 上傳版與清理

`delivery.json` 記錄影片及四份文字附件的實際 Drive ID、網址、大小與驗證方式。
原檔超過這次連接器 100 MiB 上限，改用同解析度的交付編碼，仍保留原成片：

```sh
caffeinate -i ffmpeg -nostdin -n -i "$P/renders/final.mp4" \
  -map 0:v:0 -map 0:a:0 -c:v libx264 -preset slow -crf 18 -threads 6 \
  -pix_fmt yuv420p -c:a copy -movflags +faststart "$P/renders/final-drive.mp4"
```

`-n` 保護既有成片；重製請先指定新檔名。上傳版經完整解碼、原版全片 SSIM、
AAC 封包雜湊及獨立 QA 目錄驗證。不要把原版的檢查結果冒稱新編碼的結果。

`tidy.json` 保留雙版本成片、QA 證據與選定 look；清單在 `cleanup-plan.json`。
目前只做 dry run，待使用者確認舊渲染刪除範圍。清理後若需重新渲染，
從既有圖層執行 `render.py shots` 再 `render.py burn` 即可重建影片快取；
旁白、時間軸、目前圖層與修正過字型的來源 PDF 不刪。
