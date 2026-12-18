# Market Lab: an NSE market dashboard you run on your own computer

A free, open-source dashboard for the Indian stock market. It runs on **your** computer, fetches **public**
data, and does every calculation locally. Nobody sends you tips:
you look at the market and decide for yourself.

> **Educational software, not investment advice.** The authors are not SEBI-registered investment advisers or
> research analysts. Patterns, backtests and research notes are produced by fixed rules from public data and may be
> wrong or delayed. Backtests are not promises: past results do not predict future returns. You are responsible for
> every trade you take.

![Smart Money: every F&O stock's move since the open, the strongest and weakest stocks, sectors and live tiles](docs/smart-money.jpg)

<table><tr>
<td width="50%"><img src="docs/swing-chart.png" alt="Daily chart with the swing rules' past signals, stop and target boxes, and the current setup"><br><sub><b>Charts:</b> past signals of the swing rules with stop/target boxes, and where today's setup stands</sub></td>
<td width="50%"><img src="docs/research-note.png" alt="Plain-language company note: business, results, valuation"><br><sub><b>Research note:</b> what the company does in plain words, quarterly results and valuation from NSE filings</sub></td>
</tr></table>

![Sector Map: which sectors are beating Nifty today](docs/sector-map.jpg)

⭐ **If this helps you, please star the repo.** It helps other traders find it.

## Quick start (no coding needed)

**You do not need Claude or any AI subscription.** No paid account of any kind. This is ordinary free software that runs on your own computer.

**What you need**
- Any Windows, Mac or Linux computer with an internet connection
- **Python** (free) from [python.org/downloads](https://www.python.org/downloads/)
  - On Windows, tick **"Add python.exe to PATH"** at the bottom of the installer
- About **1 GB** of free disk space, and **10-20 minutes** for the first setup

**Windows**
1. Click the green **Code** button at the top of this page, then **Download ZIP**
2. Right-click the ZIP file and choose **Extract All**
3. Open the extracted folder and double-click **`install.bat`**. The first run takes 10-20 minutes; keep the window open
4. When it finishes, double-click **`run.bat`**. The dashboard opens in your browser at **http://localhost:8810**

**Mac**
1. Click **Code**, then **Download ZIP**, then double-click the ZIP to unpack it
2. Open **Terminal** (press Cmd+Space, type "Terminal") and run:
   ```bash
   cd ~/Downloads/market-lab-main
   bash install.sh
   ```
3. After that, start it any time with:
   ```bash
   cd ~/Downloads/market-lab-main && bash run.sh
   ```

The dashboard keeps running while the window (or Terminal) stays open, and prices update on their own.
To refresh the history and re-run the backtest, run `install.bat` (Windows) or `bash install.sh` (Mac) again.

## What's inside
- **Smart Money:** every F&O stock's move since the open, the waterfall of strongest and weakest stocks, sector chips,
  live tiles, and smart-money structure (break of structure, order blocks, fair-value gaps, liquidity sweeps).
- **Sector Map:** which sectors are beating Nifty today, this week and this month; drill into a sector and its stocks.
- **Charts:** 1-minute to daily candles with the smart-money layers. Stock charts open on the daily view and show
  the swing rules' past signals with their stop and target boxes (you can switch this layer off).
- **Research note under every stock chart:** what the company does in plain words, results for the last quarters
  (from NSE filings), valuation against its sector, peers, which parts of the economy move it, and a strengths /
  weaknesses list built from the numbers.
- **Swing Lab:** a backtest of 23 swing strategies on 5 years of daily data **that you run yourself**, a radar of
  stocks whose pattern is forming, and what kind of stocks the rules worked best in, on your data.
- **Swing Gate:** an interactive page at `http://localhost:8810/swing-gate.html` for screening a stock pool with
  `swing_gate.py`. It displays risk levels and news context; it does not place orders.
- **Stock Radar:** a standalone view at `http://localhost:8810/radar.html` for forming and triggered VCP setups.
  Optional Telegram alerts are sent when a setup first forms or a new signal triggers; no orders are placed.
- **All-stock Charts:** a searchable dashboard at `http://localhost:8810/minute.html` showing intraday minute
  charts and up to one year of daily closing-price history for stocks in the F&O live feed.
- **Standalone Chart:** `http://localhost:8810/chart.html` opens the Smart Money interactive chart on its own,
  including the existing chart layers, strategy trades, risk levels and company research note.

### Optional Telegram alerts

Create a Telegram bot, start a chat with it, then set the bot token and chat ID in the environment where Market Lab
is started. Do not put these values in source files or share them publicly.

**Windows PowerShell**
```powershell
$env:MARKET_LAB_TELEGRAM_BOT_TOKEN = "your-bot-token"
$env:MARKET_LAB_TELEGRAM_CHAT_ID = "your-chat-id"
.\run.bat
```

**Mac / Linux**
```bash
MARKET_LAB_TELEGRAM_BOT_TOKEN="your-bot-token" \
MARKET_LAB_TELEGRAM_CHAT_ID="your-chat-id" bash run.sh
```

Both variables are required. Alerts are disabled if either is missing. The first scanner run records a baseline
without sending old alerts; later newly forming setups and newly triggered signals are sent once each. Telegram
delivery requires internet access. This feature only sends informational messages and never places trades.

## Install (once)
You need **Python 3.10 or newer** ([python.org/downloads](https://www.python.org/downloads/); on Windows tick
"Add Python to PATH").

**Mac / Linux**
```bash
git clone https://github.com/heysanjeevv/market-lab.git   # or: Code > Download ZIP
cd market-lab
bash install.sh
```

**Windows:** download the repository as ZIP (green *Code* button, *Download ZIP*), unzip it, and double-click
`install.bat`.

The installer creates a private Python environment inside the folder, installs three libraries (numpy, pandas,
tzdata), downloads about 5 years of daily prices for ~520 NSE stocks and indices, and runs the
backtest. It takes 10-20 minutes the first time.

## Run
- Mac / Linux: `bash run.sh`
- Windows: double-click `run.bat`

Then open **http://localhost:8810** (it opens by itself). Keep the window running while you use it.
Refresh the data and backtest any time with `.venv/bin/python -m lab.setup` (Windows: `.venv\Scripts\python -m lab.setup`).

## Deploy on Render

The repository includes a Render Blueprint in `render.yaml`. The service runs the existing full dashboard from
`app.py`; Render supplies its listening port through the `PORT` environment variable.

1. Push the repository to GitHub.
2. In the [Render Dashboard](https://dashboard.render.com/), choose **New → Blueprint** and connect this repository.
3. Review the `market-lab` web service from `render.yaml`, then apply the Blueprint.
4. Open the service's `onrender.com` URL after the first deploy finishes.

The included Blueprint uses Render's Free plan. Free web services can sleep when idle and have an ephemeral
filesystem. The app's `data/` directory is git-ignored, so cached market history and journal files are rebuilt
or lost on restarts/redeploys; use a paid service with a persistent disk if that state must survive. First startup
also has to fetch its public market data, and NSE/Yahoo availability may affect which dashboard data loads.

## Data sources
NSE's public website (index members, quotes, company filings), Yahoo Finance (price history), Google News RSS
(headlines) and Wikipedia (company summaries), each fetched politely from your own computer for your own use. Check each source's terms before using the data for anything else.
If NSE refuses API requests with HTTP 403, Yahoo-powered prices and supported indices can still update; NSE-only
stock lists, classifications and market breadth may be unavailable until NSE access is restored.

## License
MIT. See [LICENSE](LICENSE).
