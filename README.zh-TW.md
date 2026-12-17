<div align="center">

# ◎ Paper Radar 論文雷達

**arXiv 每個工作日約有 1,500 篇新論文。Paper Radar 告訴你該讀哪幾篇，以及為什麼。**

[![GitHub stars](https://img.shields.io/github/stars/Eliot5566/paper-radar?style=social)](https://github.com/Eliot5566/paper-radar/stargazers) [![Latest release](https://img.shields.io/github/v/release/Eliot5566/paper-radar)](https://github.com/Eliot5566/paper-radar/releases) [![CI](https://github.com/Eliot5566/paper-radar/actions/workflows/ci.yml/badge.svg)](https://github.com/Eliot5566/paper-radar/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

直接問你的 coding agent、訂閱免費的每日 feed，或用 GitHub Actions 跑自己的雷達。它讀 arXiv、bioRxiv、PubMed 和任何 RSS，依你用白話寫的每個興趣給每篇論文打分。

</div>

**在 Codex 或 Claude Code 裡直接問**，不需要金鑰：

```sh
codex mcp add paper-radar -- uvx --from paper-radar paper-radar mcp
# 或：claude plugin marketplace add Eliot5566/paper-radar && claude plugin install paper-radar@paper-radar
```

接著問「今天 LLM agents 有哪些必讀論文？」或「這五個連結裡，讀書會該報哪兩篇？」（[運作方式](docs/mcp.md)）

<img src="docs/demo-agent.gif" width="720" alt="A coding agent asks Paper Radar for today's must-read papers on LLM agents">

<sub>2026-12-16 公開 Agents 雷達的真實精選，即 `radar_today` 工具回傳的內容。由 `scripts/make_demo_gif.py` 產生。</sub>

<div align="center">

<img src="docs/demo.png" width="720" alt="Paper Radar 每日頁面">

<sub>真實執行結果：Jev 在 5 秒內讀完 50 篇當日 arXiv 新論文，花費 $0.002。沒有金鑰也可以用 <code>paper-radar demo</code> 看到同樣的頁面。</sub>

**[每日 feed](https://eliot5566.github.io/paper-radar/public/)** · **[在瀏覽器試用](https://eliot5566.github.io/paper-radar/try/?lang=zh)** · **[跑自己的雷達](docs/claude-quickstart.zh-TW.md)** · [English](README.md)

</div>

> **已更名：** 本專案原名 `JEV-Paper-Radar`。舊的 RSS 網址在改名後失效，請改訂閱 [eliot5566.github.io/paper-radar/public/](https://eliot5566.github.io/paper-radar/public/)。

| 我想要… | 從這裡開始 | 需要什麼 |
|---|---|---|
| 直接問 coding agent 該讀什麼 | [Codex、Claude Code 等的 MCP server 與 plugin](docs/mcp.md) | uv 或 pip；不需金鑰 |
| 直接訂閱現成的每日雷達 | [七個公開雷達與 RSS](https://eliot5566.github.io/paper-radar/public/) | 什麼都不用 |
| 每天產生自己的頁面與 RSS | [Claude API 入門教學](docs/claude-quickstart.zh-TW.md) · [English guide](docs/claude-quickstart.md) · [可 Fork 範例](https://github.com/Eliot5566/paper-radar-claude-example) | 一個 fork 加一把 API 金鑰（Claude、Gemini、Jev 或 OpenRouter） |
| 在 Claude 對話裡排序論文 | [技能 ZIP 0.2.0](https://github.com/Eliot5566/paper-radar/releases/download/claude-skill-v0.2.0/paper-radar-claude-v0.2.0.zip) · [安裝教學](docs/claude-install.md#繁體中文) · [用兩個真實連結試一次](docs/first-run.md#繁體中文) | Claude 方案；不需 pip、CSV 或額外模型 API 金鑰 |
| 安裝前先看成品 | [瀏覽器範例](https://eliot5566.github.io/paper-radar/try/?lang=zh) · [English](https://eliot5566.github.io/paper-radar/try/) · [真實論文實測](https://eliot5566.github.io/paper-radar/try/real/) | 什麼都不用 |

<sub>技能在允許連線或有 Claude 網頁工具時取得公開標題與摘要，仍使用對話額度。Claude 分數是自述的未校準數字，[初步觀察與限制](docs/claude-calibration.md)在此。試用過了嗎？歡迎[回報首次使用經驗](https://github.com/Eliot5566/paper-radar/issues/new?template=first-run.yml)，成功與卡住都歡迎。</sub>

---

arXiv 每月新投稿已超過 3 萬篇（[2026 年 6 月為 32,040 篇](https://blog.arxiv.org/2026/07/09/arxiv-now-hosts-over-3-million-articles/)），平均每個公告日約 1,500 篇。關鍵字提醒會漏掉用詞不同的論文；embedding 推薦會悄悄丟掉「不像你以前讀過」的東西；每天用聊天型 LLM 讀完全部，又慢又貴。

Paper Radar 的做法：每一篇新論文都依照你用白話寫的興趣逐條**判斷**，每個興趣得到一個機率，而不是一段生成的文字，所以不用解析、也不會產生選項以外的答案。TypeSafe 的 [Jev](https://typesafe.ai/blog/introducing-system-one-models-and-jev) 和 Google 的 Gemini Decision 1 這類判斷模型直接回傳機率；Claude 與 OpenRouter 上的模型也能用，門檻請用你自己的標註檢查。因為夠快、夠便宜，可以真的讀完*全部*，不必先粗篩。

實測（2026-09-23）：讀 50 篇花 5 秒、46,584 input tokens、約 $0.0020，平均每篇 932 tokens。換算讀完整個 arXiv（每工作日約 1,500 篇）約 $0.06／天。每次執行的實際用量都會記在 `data/runs.jsonl`。

## 先看一眼再決定要不要裝

這裡每個工作日都會自動更新一份公開雷達，不需要金鑰就能看到真實輸出：
**https://eliot5566.github.io/paper-radar/public/** （[RSS](https://eliot5566.github.io/paper-radar/public/feed.xml)）

它用的是刻意放寬的通用 AI 設定（`radar.public.toml`）。你自己的會窄得多，也有用得多。

## 每天早上你會得到

- **一個網頁**（GitHub Pages）：必讀、可能有興趣、差一點入選、被排除條件過濾掉的
- **RSS**（`feed.xml`）：可訂閱在任何閱讀器，也可以加進 Zotero（*檔案 → 新增 Feed*）
- **選配通知**：Slack、Discord、Telegram、Email
- **選配一句話摘要**：只替前 10 篇用任意 LLM 寫繁體中文 TL;DR（cascade 模式）
- **完整審計紀錄**：每個判斷、機率、模型版本都 commit 在 `data/`

## 5 分鐘上手（不需要伺服器）

1. **Fork 這個 repo**，到你 fork 的 **Actions** 分頁按下啟用 workflows（GitHub 對新 fork 預設關閉）。
2. **在 [`radar.toml`](radar.toml) 寫下你的興趣**，一條興趣一句白話：
   ```toml
   [[interests]]
   id = "agent_eval"
   label = "Agent 評測"
   text = "Benchmarks or methods for evaluating LLM agents on multi-step tool-use tasks"
   ```
   興趣用英文寫效果最好，因為論文摘要是英文。
3. **加入金鑰**：*Settings → Secrets and variables → Actions*
   - `TYPESAFE_API_KEY`（[console.typesafe.ai](https://console.typesafe.ai/settings/keys)），**或**
   - `OPENROUTER_API_KEY`：如果你還在 TypeSafe 的等候名單上，把 `backend` 設為 `"openrouter"`、`model` 設為 `"typesafe/jev-1.13"`。[OpenRouter 不需排隊](https://openrouter.ai/typesafe/jev-1.13)。
4. **開啟 Pages**：*Settings → Pages → Source: GitHub Actions*
5. **執行**：*Actions → Paper Radar → Run workflow*（第一次可在 limit 填 `50` 便宜試跑）

之後每個工作日 UTC 06:00（台灣時間 14 點）自動執行，預留資料來源更新時間；GitHub 排程仍可能延遲。

### 使用 Claude

建議從 [Claude 入門教學](docs/claude-quickstart.zh-TW.md)開始：離線示範、每次 20 篇的入門設定、API 金鑰、使用量檢查與個人標註驗證。也可安裝選用的 [Claude Code 技能](skills/paper-radar/SKILL.md)，或使用[完整自動發布範例](https://github.com/Eliot5566/paper-radar-claude-example)。

真實判斷需要 `ANTHROPIC_API_KEY`，API 另行計費，不包含在 Claude 聊天訂閱裡。Claude 自述分數不是校準過的機率；本專案的 Jev benchmark 不能直接套用。遇到問題可[回報設定問題](https://github.com/Eliot5566/paper-radar/issues/new?template=setup-help.yml)，或到[討論區分享使用經驗](https://github.com/Eliot5566/paper-radar/discussions)。

### 使用 Gemini Decision 1

有 Gemini API 金鑰也可以用 Gemini Decision 1 判斷：同一條 pipeline、同一個校準步驟，不需要 Jev 等候名單。它是這裡唯一另一個決策模型而非對話模型：同樣的三種問題（noul / choice / score），一次前向傳播就給出校準過的機率，不需要解析 JSON，也沒有修復重試。設定 `backend = "gemini"`，金鑰放在 `GEMINI_API_KEY`（[Google AI Studio](https://aistudio.google.com) 申請，免費層可做原型；付費層每百萬輸入 tokens $0.10、輸出 $0，`jev.price_per_mtok = 0.10`、`jev.output_price_per_mtok = 0.0`）。

兩個誠實提醒：第一，**校準是 Google 的說法，不是你在自己資料上量的**，先用 `paper-radar label` 標幾十篇再 `paper-radar calibrate`，Jev 的閾值不能直接套用；第二，**README 裡的 benchmark 數字只屬於 Jev**，Cochrane 篩選結果不能套到 Gemini。它的 noul 被夾在 [0.01, 0.99]，永遠不會宣稱完全確定，閾值設超過 0.99 永遠不會命中。免費層每分鐘 200 次請求、50,000 tokens，請把 `jev.requests_per_minute` 設低一點（入門設定用 30）。

## 10 秒試玩（不需金鑰）

```bash
python -m pip install "paper-radar==0.2.0"
paper-radar demo
```

在自己的電腦上跑真實資料時，把金鑰放在 `radar.toml` 旁邊的 `.env`（已被 git 忽略，不會上傳）：

```bash
echo "TYPESAFE_API_KEY=你的金鑰" > .env
paper-radar check
paper-radar run --limit 50
```

真正的環境變數優先於 `.env`，所以同樣的指令在 GitHub Actions 上也一樣可用。

## 怎麼寫出 Jev 答得好的興趣

Jev 會照字面讀你的句子（見 [Jev 1.13 已知限制](https://docs.typesafe.ai/model-jaggedness/jev-1.13)）。`paper-radar check` 會自動提醒常見陷阱：

- 一條興趣只放一個概念，「A 和 B」拆成兩條
- 不要在興趣裡寫否定句；把「不要 X」改成 `[[exclude]]`，並用正面敘述（例如「主要應用是醫學影像」）
- 不要要求比較日期或數字，這些交給程式
- 次要興趣用 `weight = 0.5` 降權

實測（同一天 299 篇）：寫成單一明確概念的兩條興趣（「提出 benchmark 或評測方法」、「讓推論更快或更便宜」）各命中 14 篇高信心結果；同一組設定裡另外三條寫得籠統的（例如「明顯優於既有方法」）一篇都沒超過 0.95。

## 一鍵教它你的口味

頁面上每篇論文都有 👍 / 👎 兩個連結，點下去會開一個預先填好的 GitHub issue（標題是
`radar-label: <論文 id> yes`），送出就結束了。下一次執行會把這些 issue 收進
`data/labels.jsonl`、自動關閉它們，`calibrate` 就拿這些標註幫你調門檻。

在 GitHub Actions 上，連結會自動指向你自己的 repo（讀 `GITHUB_REPOSITORY`），所以 fork 不需要任何設定。
本機使用時，在 `radar.toml` 設 `output.feedback_repo = "owner/name"`，或執行 `paper-radar harvest --repo owner/name`。

## 校準到「你」

TypeSafe 公布的準確率與校準數據是自評的。用你自己的判斷來驗證：

```bash
paper-radar label 2609.01234 yes
paper-radar label 2609.04321 no
paper-radar calibrate --precision 0.9 --recall 0.9
```

會輸出 Brier score、ECE（期望校準誤差）、precision/recall 表，並建議達到目標的門檻值。

## 誠實的限制

- 只看摘要，不讀全文
- Jev 於 2026 年 9 月才以 early access 推出，官方數據尚無獨立重現，請固定 `model` 版本並用 `calibrate` 自行驗證
- 標題與摘要（公開資料）會送到你選的 API 供應商
- 本專案與 TypeSafe AI 無關聯

MIT 授權。

0.2.0 已加入判斷請求的使用量稽核（更早版本未包含）：`data/usage.jsonl` 保留輸入、輸出、快取與格式修復／失敗請求；缺少使用量或費率時顯示費用未知。歷史輸入估算不當成完整帳單，額外 TL;DR 生成也不在此範圍。詳見[使用量與成本說明](docs/usage-and-cost.md)。
