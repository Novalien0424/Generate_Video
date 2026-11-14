# 內容與出處核對

- 權威內容：V11；Slides V1–V7 分別 12、12、12、16、12、12、13 頁。
  校驗值及逐頁文字在 `source-manifest.json`、`work/source-review/inventory.json`。
- V1 的 300 萬、2.7 年有標示示範假設，不是實測；旁白「幻覺」保持原用語。
- 5% 管理費為規劃假設，計算期間／範圍、報價和實際可完成區域仍待確認。
- 電價即將調整是案例的待查證情境，不改寫成實際已公告的漲價或日期。
- 原對話中的 HEVC 保留，到 S17 才更正為 HVAC；BA 指樓宇自動化。
- V4 已做「說人話」；V5 未套 Delta；V6 套版仍 12 頁；V7 加 Agenda 成 13 頁。
- 原圖為情境示意，不作台達真實廠區、員工或現場節能成果證據。

## 外部查核（2026-10-22）

- [ENERGY STAR 維運建議](https://www.energystar.gov/buildings/save-energy-commercial-buildings/ways-save/om-best-practices)：排程、設定與維運追蹤的一般方法，不是本案效益證明。
- [FEMP 建築調校](https://www.energy.gov/cmei/femp/re-tuning-federal-buildings)：資料與現場檢查、調整及驗證；不引用他案節電比例。
- [IEA 2026](https://www.iea.org/reports/key-questions-on-energy-and-ai/executive-summary)：資料中心用電壓力背景，不能確認本案電價。
- [Microsoft Copilot 官方說明](https://support.microsoft.com/en-us/microsoft-365-copilot/get-started-with-microsoft-365-copilot-chat)：
  以官方 `copilot-home-hero.png` 作介面參考，本機 `input/references/`。合成介面一律標「教學模擬」，無公司帳號／資料。
  模型、外掛、範本與子代理取決於公司設定；V11 的歷史對話不代表內建功能保證。
- [Delta 品牌視覺](https://www.deltaww.com/new-brand-identity/en/index.html)：Progression Bar、Energy Loop。
  主要規範採已找回的個人 Work 技能 v2 及其保留的官方 2026 範本，非聲稱台達核准本片。
- [Edge TTS 原始專案](https://github.com/rany2/edge-tts)：免費線上 demo；使用已列出的台灣男聲，不使用付費備援。

## 引用邊界

未把網站宣傳文字、營收、主管姓名、歷史公司數據放進影片。
已找到 Work 技能，不需要以網路影片代替來源；不宣稱觀看了最新 YouTube 影片。
可編輯 HTML 是影片圖文來源；原 PPTX 不修改，新增圖文不宣稱為官方簡報母版。

## V3 介面校正來源（2026-10-22）

使用者要求接近 Copilot 商務版的實際文字尺寸。本輪主要參考改為
[Microsoft Support 的實際對話視窗](https://support.microsoft.com/en-au/microsoft-365-copilot/use-copilot-chat-for-long-running-multi-step-work)
所附 `chat-advanced.png`；取其窄側欄、Work IQ／Auto、右側使用者泡泡、普通 AI 回覆與固定輸入框的版面，沒有示範圖中的進階任務工作流。
[Fluent 2 typography](https://fluent2.microsoft.design/typography) 提供 Segoe UI 與14px基本網頁字級參考。
訊息選用16px／25px行高，整體125%呈現為20px；這是依公開截圖比對後的重建尺寸，非登入租戶量得的精確CSS。
Chrome實際字型為Microsoft官方CDN的Segoe UI及macOS原生PingFang TC。
來源URL、字型URL、雜湊與限制保存在 `input/references/copilot-business/sources.json`。
所有對話保留原文，非公司帳號實錄；跨平台客製指令的來源標示置於介面外。
