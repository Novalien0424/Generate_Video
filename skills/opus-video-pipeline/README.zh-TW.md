# opus-video-pipeline：用 Claude Code + Opus 5.5 做教學影片與 MV（個人用途、零額外費用）

兩種模式共用同一套工具：

- **教學解說（explainer，主力）**：旁白就是時間軸。先寫腳本與事實清單 → 你確認 → 產生旁白 → 每一幕的畫面長度完全對齊旁白 → 合成。
- **MV**：Suno 的歌就是時間軸（沿用上一版流程）。

除了 Claude 訂閱的使用量，其餘全部在你的 Mac mini 本機或免費服務上跑。Suno 不計入。

## 第一次安裝

1. 解壓後放到要做影片的 repo：`.claude/skills/opus-video-pipeline/`
2. 在 repo 根目錄執行：
   ```bash
   bash .claude/skills/opus-video-pipeline/scripts/setup.sh --engine hyperframes --tts --manim
   ```
   需要 FFmpeg、Node 22+、Python 3.10+。Manim 在 macOS 另需 `brew install cairo pango pkg-config`；
   畫數學式要 LaTeX：`brew install --cask basictex`。
3. 之後每次都用這個啟動 Claude Code：
   ```bash
   bash .claude/skills/opus-video-pipeline/scripts/safe-claude.sh
   ```
   它只在 Claude Code 這個行程裡移除 `ANTHROPIC_API_KEY` 和各種付費服務金鑰，你的 shell、OpenClaw 不受影響。
   進去後打 `/status`，確認顯示的是你的訂閱方案，而不是 API key。

## 不會多花錢的關鍵設定

- **`ANTHROPIC_API_KEY`**：只要啟動 Claude Code 的環境裡有這個變數，就會改走 API 計費。`cost_guard.sh` 會擋下來，`safe-claude.sh` 會自動排除。
- **Claude 方案的「使用額度加購 / usage credits」**：請保持關閉。這樣用完額度只會暫停，不會開始按 API 價格計費。
- **HyperFrames 詢問是否登入 HeyGen**：一律選離線或本機。
- **雲端算圖**：不要用 HyperFrames cloud / Lambda，也不要用 Remotion Lambda。

完整清單與原因在 `references/zero-cost.md`。

## 旁白聲音（全部免費）

| 方式 | 特性 |
|---|---|
| `--engine say` | macOS 內建 Meijia（台灣華語），離線、零安裝。可在系統設定下載「增強版」語音提升品質 |
| `--engine edge-tts` | 免費線上服務，台灣華語音質最好（曉臻、曉雨、雲哲）；屬非官方用途 |
| `--engine cmd` | 接任何本機模型（CosyVoice、Qwen3-TTS、mlx-audio）；16GB 記憶體建議用小模型、一次一幕 |

字幕預設是逐句時間；需要逐字的話，可以用 WhisperX，或直接把你現有的 SenseVoice（sherpa-onnx）轉錄結果餵給 `align_lyrics.py`。

## 在 Claude Code 裡怎麼開始

> 用 opus-video-pipeline 做一支 2 分鐘的教學影片，主題是「為什麼天空是藍的」，
> 對象是國中生，台灣華語旁白用 edge-tts，16:9，配一首我從 Suno 做的純音樂 input/bed.wav。

它會依序：做零成本檢查 → 跟你確認需求 → 交出腳本和 FACTS.md 等你核可 → 產生旁白（可以先試聽一幕）→ 分鏡等你核可 → 逐幕製作 → 合成（音樂自動壓在旁白底下）→ QA 檢查並附關鍵畫面縮圖。

## 這次的檢核與更新重點

- 對照 9 月底到今天的社群做法（Deedy 的工作流、彙整 1,242 篇 Opus 5.5 影片的研究、180 個影片 skills 的清單），整理成 `references/opus55-playbook.md`。核心原則：先文字後畫面、旁白當時鐘、每格畫面是時間的函數、先看縮圖再完整算圖、事實與公式要另外把關。
- 新增教學模式：`narrate.py`、`compose.py --voice --music`（旁白與音樂混音，自動壓低音樂）、Remotion 的 `useNarration()`、Manim／HyperFrames／Remotion 的分工指南。
- 新增零成本防護：`cost_guard.sh`、`safe-claude.sh`。
- `setup.sh` 只安裝需要的 21 個 HyperFrames skills（原本 40 個），減少每次對話佔用的使用量。
- Remotion 改為個人用途免費，不再列為需要授權的檢查點。

## 測試狀態

**沙盒實測通過（皆用合成的測試素材）：**
- MV 模式全流程
- 教學模式全流程：中英混合腳本 → 旁白 → 場景時間 → 字幕 → 混音 → QA
- 費用檢查與金鑰排除
- 實際從 GitHub 安裝 skills，`hyperframes doctor` 通過
- TypeScript strict 型別檢查

**沒有實測（沙盒是 Linux、沒有網路模型或 Chrome）：**
- macOS `say`、edge-tts 連線
- WhisperX、Manim 安裝
- HyperFrames／Remotion 實際算圖

第一次在 Mac 上跑到這幾步時，請留意輸出訊息。
