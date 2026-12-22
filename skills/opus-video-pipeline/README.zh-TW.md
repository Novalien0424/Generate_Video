# opus-video-pipeline：用 Claude Code + Opus 5.5 以程式算出畫面，做教學影片與 MV

兩種模式共用同一套工具：

- **教學解說（explainer，主力）**：旁白就是時間軸。先寫腳本與事實清單 → 你確認 → 產生旁白 → 每一幕的畫面長度完全對齊旁白 → 合成。
- **MV**：Suno 的歌就是時間軸（沿用上一版流程）。

畫面一律在本機用程式算圖；試作（demo）的聲音與音樂用本機或免費工具。最終版在你確認 demo 之後才可使用付費聲音或音樂（ElevenLabs、Suno）；按量計費的 API 會先報價。影片生成 API 只有你明確指定時才使用，也不使用 LTX。

## 第一次安裝

1. Clone 這個 repo，這個 skill 在 `skills/opus-video-pipeline/`（完整步驟見 repo 根目錄的 `README.md`）。
2. 在 repo 根目錄執行（會建立 Python 3.12 的 `.venv-mv`，並安裝 `requirements.txt`）：
   ```bash
   bash skills/opus-video-pipeline/scripts/setup.sh --engine hyperframes --tts --manim --global
   ```
   需要 FFmpeg、Node 22+、uv（Python 3.12）。Manim 在 macOS 另需 `brew install cairo pango pkg-config`；
   畫數學式要 LaTeX：`brew install --cask basictex`。
3. 之後每次都用這個啟動 Claude Code：
   ```bash
   bash skills/opus-video-pipeline/scripts/safe-claude.sh
   ```
   它只在 Claude Code 這個行程裡移除 `ANTHROPIC_API_KEY` 和各種付費服務金鑰，你的 shell、OpenClaw 不受影響。
   要製作最終版付費配音（ElevenLabs、Azure）時，改用 `safe-claude.sh --with-audio-keys`。
   進去後打 `/status`，確認顯示的是你的訂閱方案，而不是 API key。

## 不會多花錢的關鍵設定

- **`ANTHROPIC_API_KEY`**：只要啟動 Claude Code 的環境裡有這個變數，就會改走 API 計費。`cost_guard.sh` 會擋下來，`safe-claude.sh` 會自動排除。
- **Claude 方案的「使用額度加購 / usage credits」**：請保持關閉。這樣用完額度只會暫停，不會開始按 API 價格計費。
- **HyperFrames 詢問是否登入 HeyGen**：一律選離線或本機。
- **雲端算圖**：不要用 HyperFrames cloud / Lambda，也不要用 Remotion Lambda。

完整規則在 `references/cost-policy.md`。

## 旁白聲音（試作免費；最終版可選付費）

| 方式 | 特性 |
|---|---|
| `--engine say` | macOS 內建 Meijia（台灣華語），離線、零安裝。可在系統設定下載「增強版」語音提升品質 |
| `--engine edge-tts` | 免費線上服務，台灣華語音質最好（曉臻、曉雨、雲哲）；屬非官方用途 |
| `--engine cmd` | 接任何本機模型（BreezyVoice 台灣口音、VoxCPM、mlx-audio）；16GB 記憶體建議用小模型、一次一幕。最終版也可透過它呼叫 ElevenLabs，須先盲聽比較與報價（`references/audio.md`） |

字幕預設是逐句時間；需要逐字的話，可以用 WhisperX，或直接把你現有的 SenseVoice（sherpa-onnx）轉錄結果餵給 `align_lyrics.py`。

## 在 Claude Code 裡怎麼開始

開新影片時，它會先問你想做哪一類影片、想要什麼風格（教學解說、MV、短動態片、角色動畫短片，再依類型列出風格選項），再決定用我們自己的引擎，還是交給之前調查過的工具包：Take One（21 種風格，適合風格鮮明的 MV）、cinetic（發表會短片、節拍對齊的動態設計）、claude-animation-base（P(doom) 那種紙感水彩角色動畫）、huashu-art-motion（莫內、梵谷、水墨、像素等 36 種畫風，加上 3b1b、Kurzgesagt 等解說語法）。這些工具包固定在指定版本，存放在本機（`scripts/toolkits.sh list` 可以查看），只負責畫面設計與算圖；核可流程、音訊時間軸、合成、檢查與審片仍由本流程負責。各工具包和本專案規則衝突的地方，以及我們怎麼處理，都寫在 `references/toolkit-routes.md`。

> 用 opus-video-pipeline 做一支 2 分鐘的教學影片，主題是「為什麼天空是藍的」，
> 對象是國中生，台灣華語旁白用 edge-tts，16:9，配一首我從 Suno 做的純音樂 input/bed.wav。

它會依序：做費用檢查 → 跟你確認需求 → 交出腳本和 FACTS.md 等你核可 → 產生試作旁白 → 設計風格（TREATMENT.md 與三個約 20 秒的風格測試）→ 分鏡 → 逐幕製作 → 合成（音樂自動壓在旁白底下）→ 自動檢查加上獨立審片（最多三輪）。想做原創歌曲的 MV，會先陪你寫詞與 Suno 風格提示（`references/songwriting.md`）。

## 這次的檢核與更新重點

- 對照 9 月底到今天的社群做法（Deedy 的工作流、彙整 1,242 篇 Opus 5.5 影片的研究、180 個影片 skills 的清單），整理成 `references/community-practice.md`。核心原則：先文字後畫面、旁白當時鐘、每格畫面是時間的函數、先看縮圖再完整算圖、事實與公式要另外把關。
- 新增教學模式：`narrate.py`、`compose.py --voice --music`（旁白與音樂混音，自動壓低音樂）、Remotion 的 `useNarration()`、Manim／HyperFrames／Remotion 的分工指南。
- 新增費用防護：`cost_guard.sh`、`safe-claude.sh`（2026-10-15 起：做最終版付費配音時改用 `safe-claude.sh --with-audio-keys`）。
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
