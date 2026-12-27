# MarketPulse Advanced AI & ML

## Included modules
- Historical price dashboard and chart
- Experimental Random Forest next-session estimate with chronological holdout MAE
- Keyword-based news sentiment from Google News RSS
- Grounded rule-based stock assistant
- Multi-stock comparison
- K-Means stock grouping
- Historical volatility and maximum drawdown
- RSI, MACD, SMA, EMA and Bollinger Bands
- K-Means historical regime grouping
- Isolation Forest anomaly detection
- SQLite sample portfolio

## Run on Windows
1. Extract this folder.
2. Open a terminal in the `MarketPulse_Advanced` folder.
3. Create a virtual environment:
   `py -m venv venv`
4. Activate it:
   `venv\\Scripts\\activate`
5. Install packages:
   `pip install -r requirements.txt`
6. Optional: copy `.env.example` to `.env` and add your Anthropic API key if you later connect a hosted LLM. The included assistant does not require an API key.
7. Start:
   `python -m uvicorn backend.main:app --reload`
8. Open `http://127.0.0.1:8000`.

## Important limitations
Yahoo Finance through yfinance is unofficial and may be delayed or unavailable. This is not a live trading feed.
The prediction is an experimental Random Forest estimate, not a dependable forecast. It is trained on historical daily features and tested on a chronological holdout, but the small feature set and market non-stationarity limit reliability.
Sentiment uses a transparent keyword baseline, not a trained transformer model. RSS headlines may be irrelevant or duplicated.
Clustering/regime labels are statistical groupings, not predictions. Portfolio values use latest available quotes and ignore taxes, fees, dividends and corporate actions.
The chatbot is a deterministic, data-grounded assistant, not a generative AI model. This avoids requiring paid API access and avoids fabricated answers.
All modules are educational and not investment advice.

## API documentation
Open `http://127.0.0.1:8000/docs`.
