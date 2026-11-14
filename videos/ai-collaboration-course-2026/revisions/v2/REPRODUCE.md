# V2 重製與交付

沿用 HTML/CSS → Chrome/Puppeteer → FFmpeg 9.0.1；環境版本與首版一致。
從 repository 根目錄執行。`VIDEO_REVISION=v2` 必須保留，以免操作首版路徑。

```sh
export VIDEO_REVISION=v2
P=videos/ai-collaboration-course-2026
PY=.venv-mv/bin/python
$PY "$P/produce.py" prepare
caffeinate -i "$PY" -u "$P/produce.py" voice
$PY "$P/produce.py" timing
$PY "$P/produce.py" caption-images
$PY "$P/visuals.py" shots
caffeinate -i node "$P/capture.mjs" shots
$PY "$P/qa.py" content-check
caffeinate -i "$PY" -u "$P/render.py" shots --workers 2
caffeinate -i "$PY" "$P/render.py" burn
caffeinate -i "$PY" skills/opus-video-pipeline/scripts/compose.py \
  --video "$P/renders/v2/raw.mp4" --voice "$P/work/v2/narration.wav" \
  --out "$P/renders/v2/final.mp4" --offset 0 --tp -1.5
caffeinate -i "$PY" skills/opus-video-pipeline/scripts/verify.py \
  --final "$P/renders/v2/final.mp4" --expect-size 1920x1080 --expect-fps 30 \
  --max-frames 24 --frame-width 960 --tp -1.5 --timeline "$P/work/v2/qa-timeline.json"
ffmpeg -v error -i "$P/renders/v2/final.mp4" -f null -
$PY "$P/qa.py" subtitle-check
$PY "$P/qa.py" final-pack
```

免費 Edge 語音快取以稿件、聲音與合成速率雜湊；無付費備援。
旁白 +15% 是重新合成，不是後製變速。`timing` 在原文較多的段落後加入明確閱讀靜音，
所有場景、字幕、章節以新音訊建立，沒有沿用首版時間碼。
S21 把段尾 2.373 秒留白移至「第二組」前，讓兩組對照各停留約 7 秒，
並同步位移該句之後的 WordBoundary；原始服務音檔與 metadata 完整保留。
原始投影片高解析預覽仍取自 `work/slides-hd/`，不在 v2 重建來源素材。

`motion_v2.py` 記錄鏡頭最短閱讀時間、語意提示及圖層揭示；`capture.mjs` 擷取
各元素及底圖，`render.py` 逐項淡入／12 px 緩出，出現後固定。原文與封面從首格可讀。
每個鏡頭檢查畫格數、解析度、fps，快取包含圖層、時長、事件資料。
所有字型／原始對話／來源檔保持首版完整性。字幕是 44.8 px 的透明 PNG，不含底板。

個別修復用 `node "$P/capture.mjs" shots S21-`，再重跑 render/burn/compose 與受影響 QA。
未要求的清理不執行。首版、修訂來源、完整語音與 QA 證據保留。
獨立評審是子代理靜態／序列影格檢查，不是 Fable，也不是實際聽感評審。
