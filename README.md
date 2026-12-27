# MarketPulse

### Financial Market Intelligence Platform

**Explore. Analyze. Understand.**

MarketPulse is a full-stack financial market analysis platform built to explore Indian equities through historical market data, interactive visualizations, technical indicators and portfolio insights.

\<p align="center">   \<a href="[https://marketpulse-j981.onrender.com/](https://marketpulse-j981.onrender.com/)">     \<img src="[https://img.shields.io/badge/OPEN_LIVE_APPLICATION-1D8A70?style=for-the-badge](https://img.shields.io/badge/OPEN_LIVE_APPLICATION-1D8A70?style=for-the-badge)" />   \</a>   \<a href="[https://github.com/interestmakes123-maker/MarketPulse](https://github.com/interestmakes123-maker/MarketPulse)">     \<img src="[https://img.shields.io/badge/SOURCE_CODE-24292F?style=for-the-badge&logo=github&logoColor=white](https://img.shields.io/badge/SOURCE_CODE-24292F?style=for-the-badge\&logo=github\&logoColor=white)" />   \</a> \</p>

---

## Project Overview

MarketPulse brings essential stock market tracking and analytical capabilities into a single web application. It allows users to search for Indian stocks, examine historical price movements, compare securities and explore market indicators through an interactive dashboard.

The application combines frontend technologies, Python-based backend services, financial data retrieval and analytical processing to create a unified market exploration experience.

## Platform Capabilities

| Module              | Functionality                                |
| :------------------ | :------------------------------------------- |
| Market Explorer     | Stock search and historical market data      |
| Price Visualization | Interactive charts and price trends          |
| Technical Analysis  | RSI, MACD and moving averages                |
| Risk Intelligence   | Historical volatility and maximum drawdown   |
| Market Regime       | Historical pattern classification            |
| Anomaly Analysis    | Detection of unusual historical patterns     |
| Stock Comparison    | Comparative stock analysis                   |
| Portfolio Manager   | Holdings and investment performance tracking |
| Market Assistant    | Chatbot for available market information     |
| News Insights       | Market-related news information              |
| Report Generation   | Downloadable PDF reports                     |

## Technology Stack

\<p>   \<img src="[https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white](https://img.shields.io/badge/Python-3776AB?style=flat-square\&logo=python\&logoColor=white)" />   \<img src="[https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white](https://img.shields.io/badge/FastAPI-009688?style=flat-square\&logo=fastapi\&logoColor=white)" />   \<img src="[https://img.shields.io/badge/HTML5-E34F26?style=flat-square&logo=html5&logoColor=white](https://img.shields.io/badge/HTML5-E34F26?style=flat-square\&logo=html5\&logoColor=white)" />   \<img src="[https://img.shields.io/badge/CSS3-1572B6?style=flat-square&logo=css3&logoColor=white](https://img.shields.io/badge/CSS3-1572B6?style=flat-square\&logo=css3\&logoColor=white)" />   \<img src="[https://img.shields.io/badge/JavaScript-F7DF1E?style=flat-square&logo=javascript&logoColor=black](https://img.shields.io/badge/JavaScript-F7DF1E?style=flat-square\&logo=javascript\&logoColor=black)" />   \<img src="[https://img.shields.io/badge/Chart.js-FF6384?style=flat-square&logo=chartdotjs&logoColor=white](https://img.shields.io/badge/Chart.js-FF6384?style=flat-square\&logo=chartdotjs\&logoColor=white)" />   \<img src="[https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white](https://img.shields.io/badge/SQLite-003B57?style=flat-square\&logo=sqlite\&logoColor=white)" />   \<img src="[https://img.shields.io/badge/Render-46E3B7?style=flat-square&logo=render&logoColor=black](https://img.shields.io/badge/Render-46E3B7?style=flat-square\&logo=render\&logoColor=black)" /> \</p>

| Category             | Tools                      |
| :------------------- | :------------------------- |
| Frontend Development | HTML, CSS, JavaScript      |
| Data Visualization   | Chart.js                   |
| Backend Development  | Python, FastAPI, Uvicorn   |
| Financial Data       | Yahoo Finance (`yfinance`) |
| Data Processing      | Pandas, NumPy              |
| Database             | SQLite                     |
| Deployment           | Render                     |
| Version Control      | Git and GitHub             |

## Application Architecture

MarketPulse follows a layered application architecture:

**Presentation Layer**

Responsive web interface developed using HTML, CSS and JavaScript. It provides the dashboard, charts, search interface and user interactions.

**Backend Layer**

FastAPI handles application requests, API endpoints, market-data operations and communication between application components.

**Analytics Layer**

Python services process historical market information and calculate technical and risk-related indicators.

**Data Layer**

SQLite supports application data storage, while Yahoo Finance through `yfinance` provides market information.

## Repository Organization

The source code is organized into two primary application directories:

| Directory / File    | Responsibility                               |
| :------------------ | :------------------------------------------- |
| `frontend/`         | User interface and client-side functionality |
| `backend/`          | API endpoints and application logic          |
| `backend/services/` | Market-data and analytical services          |
| `requirements.txt`  | Python dependencies                          |
| `.gitignore`        | Files excluded from version control          |

## Getting Started

### Prerequisites

- Python 3.10 or later
- Git
- Internet connection

### Installation

**Clone the repository**

```bash
git clone https://github.com/interestmakes123-maker/MarketPulse.git
```

**Navigate to the project directory**

```bash
cd MarketPulse
```

**Install dependencies**

```bash
pip install -r requirements.txt
```

**Start the application**

```bash
python -m uvicorn backend.main:app --reload
```

Open the application in your browser:

`http://localhost:8000`

## Key Project Objectives

- Develop a complete frontend and backend web application.
- Integrate external financial market data.
- Implement interactive financial visualizations.
- Apply data processing and analytical techniques.
- Build API-based communication between application layers.
- Deploy a publicly accessible web application.

## Data Disclaimer

MarketPulse retrieves financial information through Yahoo Finance using `yfinance`. Data availability and update frequency depend on the provider; information may be delayed or historical.

Technical indicators, risk measurements and historical market classifications are informational tools. They do not guarantee future market movements or constitute investment recommendations.

## Developer

**Sneha S D**

B.Tech — Artificial Intelligence and Data Science

[GitHub Repository](https://github.com/interestmakes123-maker/MarketPulse) · [Live Application](https://marketpulse-j981.onrender.com/)

---

\<p align="center">
&#x20; \<sub>MarketPulse | Financial Data · Technology · Analytics\</sub>
\</p>\
---

## Application Screenshots

### Dashboard
![Dashboard](screenshots/Dashboard.png.png)

### Historical Data
![Historical Data](screenshots/historical.png)

### Stock Comparison
![Stock Comparison](screenshots/stockcomparision.png)

### Portfolio Analyzer
![Portfolio Analyzer](screenshots/PORTFOLIO%20ANALYZER.png)

### Risk Centre
![Risk Centre](screenshots/RISK%20CENTRE.png)

### Market Regime
![Market Regime](screenshots/MARKET%20REGIME.png)

### AI Price Estimate
![AI Price Estimate](screenshots/AI%20PRICE%20ESTIMATE.png)

### Market Assistant
![Market Assistant](screenshots/MARKET%20PULSE%20AI%20ASSISTANT.png)

### News Sentiment Centre
![News Sentiment](screenshots/NEWS%20SENTIMENT%20CENTRE.png)

### Anomaly Detection
![Anomaly Detection](screenshots/ANOMALY%20DETECTION.png)

### ML Stock Clustering
![ML Stock Clustering](screenshots/ML%20STOCK%20CLUSTERING.png)
