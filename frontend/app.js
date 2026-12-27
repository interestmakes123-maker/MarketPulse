
const $ = id => document.getElementById(id);

let chart = null;
let currentStock = "";
let historicalRecords = [];
let selectedHistoryYear = "";
let selectedHistoryMonth = "";

const months = [
    "January", "February", "March", "April",
    "May", "June", "July", "August",
    "September", "October", "November", "December"
];

let selectedStockName = "";
let searchTimer = null;
let searchRequest = 0;

// ---------------- API ----------------

const api = async (path, options = {}) => {
    const r = await fetch("/api" + path, {
        headers: { "Content-Type": "application/json" },
        ...options
    });

    const d = await r.json();

    if (!r.ok) {
        throw Error(d.detail || "Request failed");
    }

    return d;
};

// ---------------- STOCK SEARCH ----------------

function setupStockSearch() {
    const input = $("symbol");
    const box = $("stockSuggestions");

    if (!input || !box) return;

    const style = document.createElement("style");

    style.textContent = `
        .stock-search {
            position: relative;
        }

        .search-input-wrap {
            position: relative;
            flex: 1;
            min-width: 180px;
        }

        .search-input-wrap #symbol {
            width: 100%;
        }

        .stock-suggestions {
            display: none;
            position: absolute;
            top: calc(100% + 8px);
            left: 0;
            right: 0;
            z-index: 1000;
            max-height: 320px;
            overflow-y: auto;
            background: #25143b;
            border: 1px solid #68447f;
            border-radius: 12px;
            box-shadow: 0 14px 35px #0008;
        }

        .stock-suggestions.show {
            display: block;
        }

        .stock-suggestion {
            display: block;
            width: 100%;
            padding: 12px 14px;
            border: 0;
            border-bottom: 1px solid #523568;
            border-radius: 0;
            background: transparent;
            color: #fff5ff;
            text-align: left;
            cursor: pointer;
        }

        .stock-suggestion:last-child {
            border-bottom: 0;
        }

        .stock-suggestion:hover,
        .stock-suggestion:focus {
            background: #39234f;
        }

        .stock-suggestion strong {
            display: block;
            font-size: 13px;
        }

        .stock-suggestion small {
            color: #c1a9d3;
            font-size: 11px;
        }

        .stock-search-message {
            padding: 12px 14px;
            color: #c1a9d3;
            font-size: 12px;
        }
    `;

    document.head.appendChild(style);

    input.addEventListener("input", () => {
        selectedStockName = "";
        clearTimeout(searchTimer);

        const query = input.value.trim();

        if (query.length < 2) {
            box.classList.remove("show");
            box.innerHTML = "";
            return;
        }

        searchTimer = setTimeout(() => {
            searchStockSuggestions(query);
        }, 350);
    });

    input.addEventListener("focus", () => {
        if (box.innerHTML.trim()) {
            box.classList.add("show");
        }
    });

    document.addEventListener("click", event => {
        if (!event.target.closest(".stock-search")) {
            box.classList.remove("show");
        }
    });

    box.addEventListener("click", event => {
        const option = event.target.closest("[data-symbol]");

        if (!option) return;

        input.value = option.dataset.symbol.replace(/\.NS$/i, "");

        selectedStockName =
            option.dataset.name || option.dataset.symbol;

        box.classList.remove("show");
        box.innerHTML = "";

        load();
    });
}

async function searchStockSuggestions(query) {
    const box = $("stockSuggestions");
    const requestId = ++searchRequest;

    box.innerHTML =
        '<div class="stock-search-message">Searching NSE stocks...</div>';

    box.classList.add("show");

    try {
        const data = await api(
            `/search?q=${encodeURIComponent(query)}&limit=12`
        );

        if (requestId !== searchRequest) return;

        const results = data.results || [];

        if (!results.length) {
            box.innerHTML =
                '<div class="stock-search-message">No NSE matches found. Try a company name or ticker.</div>';

            return;
        }

        box.innerHTML = results.map(stock => `
            <button
                type="button"
                class="stock-suggestion"
                data-symbol="${escapeHtml(stock.symbol)}"
                data-name="${escapeHtml(stock.name)}">

                <strong>${escapeHtml(stock.name)}</strong>

                <small>
                    ${escapeHtml(stock.symbol)}
                    ·
                    ${escapeHtml(stock.exchange || "NSE")}
                </small>

            </button>
        `).join("");

    } catch (error) {
        if (requestId !== searchRequest) return;

        box.innerHTML = `
            <div class="stock-search-message">
                ${escapeHtml(error.message)}
            </div>
        `;
    }
}

// ---------------- HELPERS ----------------

const money = n =>
    n == null ? "—" :
        "₹" + Number(n).toLocaleString("en-IN", {
            maximumFractionDigits: 2
        });

const metric = (label, value) =>
    `<div class="metric"><small>${label}</small><b>${value ?? "—"}</b></div>`;

const show = (id, html) => {
    $(id).innerHTML = html;
};

const fail = (id, e) => {
    show(id, `<div class="item bad">${escapeHtml(e.message)}</div>`);
};

function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, c => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    }[c]));
}

function symbols(id) {
    return $(id).value
        .split(",")
        .map(x => x.trim().toUpperCase())
        .filter(Boolean);
}

// ---------------- STOCK ANALYSIS ----------------

async function load() {
    const enteredValue = $("symbol").value.trim();

    if (!enteredValue) return;

    $("status").textContent = "Finding stock…";

    try {
        const resolved = await api(
            `/resolve?q=${encodeURIComponent(enteredValue)}`
        );

        const s = String(resolved.symbol).toUpperCase();

        currentStock = s;

        $("symbol").value = s.replace(/\.NS$/i, "");

        $("status").textContent = "Loading market data…";

        const stockPath = `/stocks/${encodeURIComponent(s)}`;

        const [q, h, t, p, r, g, a, n] = await Promise.all([
            api(stockPath),
            api(`${stockPath}/history?period=${$("period").value}`),
            api(`${stockPath}/technical`),
            api(`${stockPath}/prediction`),
            api(`${stockPath}/risk`),
            api(`${stockPath}/regime`),
            api(`${stockPath}/anomaly`),
            api(`${stockPath}/sentiment`)
        ]);

        $("stockName").textContent =
            selectedStockName || s.replace(/\.NS$/i, "");

        $("sub").textContent =
            `Latest available session: ${q.date} · ${q.data_note}`;

        $("price").textContent = money(q.price);

        $("change").textContent =
            `${q.change >= 0 ? "+" : ""}${q.change_pct.toFixed(2)}%`;

        $("change").className =
            q.change >= 0 ? "good" : "bad";

        if (chart) chart.destroy();

        chart = new Chart($("chart"), {
            type: "line",

            data: {
                labels: h.candles.map(x => x.date),

                datasets: [{
                    label: s + " close",
                    data: h.candles.map(x => x.close),
                    borderColor: "#ff65c3",
                    backgroundColor: "#ff65c322",
                    fill: true,
                    tension: .25,
                    pointRadius: 0
                }]
            },

            options: {
                responsive: true,

                plugins: {
                    legend: {
                        labels: {
                            color: "#fff5ff"
                        }
                    }
                },

                scales: {
                    x: {
                        ticks: {
                            color: "#c1a9d3",
                            maxTicksLimit: 8
                        },
                        grid: {
                            color: "#523568"
                        }
                    },

                    y: {
                        ticks: {
                            color: "#c1a9d3"
                        },
                        grid: {
                            color: "#523568"
                        }
                    }
                }
            }
        });

        show(
            "technical",

            metric("RSI (14)", t.rsi14) +
            metric("MACD", t.macd) +
            metric("MACD signal", t.macd_signal) +
            metric("SMA (20)", money(t.sma20)) +
            metric("EMA (12)", money(t.ema12)) +

            metric(
                "Bollinger range",
                `${money(t.bollinger_lower)} – ${money(t.bollinger_upper)}`
            )
        );

        show(
            "prediction",

            metric(
                "Estimated next-session close",
                money(p.estimated_next_session_close)
            ) +

            metric(
                "Model estimate",
                p.estimated_return_pct + "%"
            ) +

            metric(
                "Holdout MAE",
                p.holdout_mae_pct_points + "% points"
            ) +

            `<p class="muted">${escapeHtml(p.warning)}</p>` +

            `<p class="muted">
                Training rows: ${p.training_rows};
                test rows: ${p.test_rows}
            </p>`
        );

        show(
            "risk",

            metric(
                "Annualized volatility",
                r.annualized_volatility_pct + "%"
            ) +

            metric(
                "Maximum drawdown",
                r.max_drawdown_pct + "%"
            ) +

            metric(
                "Worst day",
                r.worst_day_pct + "%"
            ) +

            `<p class="muted">${escapeHtml(r.method)}</p>`
        );

        show(
            "regime",

            `<h3>${escapeHtml(g.regime)}</h3>` +
            `<p class="muted">${escapeHtml(g.warning)}</p>`
        );

        show(
            "anomaly",

            `<b>${a.anomaly_count} unusual historical observations</b>` +

            a.recent_anomalies.slice(-5).map(x =>
                `<div class="item">
                    ${escapeHtml(x.date)} ·
                    ${x.daily_return_pct}% return ·
                    volume ratio ${x.volume_ratio}
                </div>`
            ).join("") +

            `<p class="muted">${escapeHtml(a.warning)}</p>`
        );

        show(
            "sentiment",

            metric(
                "Average headline score",
                n.average_sentiment
            ) +

            Object.entries(n.counts).map(([k, v]) =>
                metric(escapeHtml(k), v)
            ).join("") +

            n.articles.slice(0, 5).map(x =>
                `<div class="item">
                    <a
                        target="_blank"
                        rel="noopener"
                        href="${escapeHtml(x.url)}"
                        style="color:var(--pink)">

                        ${escapeHtml(x.title)}

                    </a>
                    <br>

                    <small>
                        ${escapeHtml(x.label)} ·
                        ${escapeHtml(x.published || "")}
                    </small>
                </div>`
            ).join("") +

            `<p class="muted">
                ${escapeHtml(n.method || n.warning || "")}
            </p>`
        );

        $("status").textContent = "Analysis updated";

        await loadHistoryYears();

    } catch (e) {
        $("status").textContent = e.message;
    }
}

// ---------------- HISTORICAL YEARS ----------------

async function loadHistoryYears() {
    const yearSelect = $("historyYear");

    yearSelect.innerHTML =
        `<option value="">Select year</option>`;

    $("historyMonth").innerHTML =
        `<option value="">Select month</option>`;

    historicalRecords = [];

    show(
        "historySummary",
        "Select a year and month to view records."
    );

    $("historyBody").innerHTML =
        `<tr><td colspan="7">Select a year and month.</td></tr>`;

    $("downloadPDF").disabled = true;

    try {
        const data = await api(
            `/stocks/${encodeURIComponent(currentStock)}/history/years`
        );

        data.years.forEach(year => {
            const option = document.createElement("option");

            option.value = year;
            option.textContent = year;

            yearSelect.appendChild(option);
        });

        if (data.years.length) {
            yearSelect.value = data.years[0];
            populateMonths();
        }

    } catch (e) {
        show(
            "historySummary",
            `<div class="item bad">${escapeHtml(e.message)}</div>`
        );
    }
}

// ---------------- MONTH SELECTION ----------------

function populateMonths() {
    const monthSelect = $("historyMonth");

    monthSelect.innerHTML =
        `<option value="">Select month</option>`;

    months.forEach((month, index) => {
        const option = document.createElement("option");

        option.value = index + 1;
        option.textContent = month;

        monthSelect.appendChild(option);
    });
}

// ---------------- LOAD DAILY RECORDS ----------------

async function loadHistory() {
    const year = $("historyYear").value;
    const month = $("historyMonth").value;

    if (!currentStock || !year || !month) {
        alert("Please select a stock, year and month.");
        return;
    }

    selectedHistoryYear = year;
    selectedHistoryMonth = month;

    $("loadHistory").textContent = "Loading...";
    $("loadHistory").disabled = true;

    try {
        const data = await api(
            `/stocks/${encodeURIComponent(currentStock)}/history/monthly?year=${year}&month=${month}`
        );

        historicalRecords = data.records;

        if (!historicalRecords.length) {
            throw Error("No trading records found for this month.");
        }

        renderHistory(data);

        $("downloadPDF").disabled = false;

    } catch (e) {
        historicalRecords = [];

        $("historyBody").innerHTML =
            `<tr><td colspan="7">${escapeHtml(e.message)}</td></tr>`;

        show(
            "historySummary",
            "No historical records available."
        );

        $("downloadPDF").disabled = true;

    } finally {
        $("loadHistory").textContent = "View Records";
        $("loadHistory").disabled = false;
    }
}

// ---------------- DISPLAY TABLE ----------------

function renderHistory(data) {
    let previousClose = null;

    const rows = historicalRecords.map(record => {
        const open = Number(record.open);
        const high = Number(record.high);
        const low = Number(record.low);
        const close = Number(record.close);

        const change = previousClose === null
            ? null
            : close - previousClose;

        const changePct =
            previousClose === null || previousClose === 0
                ? null
                : (change / previousClose) * 100;

        const changeText = change === null
            ? "—"
            : `${change >= 0 ? "+" : ""}${money(change)}`;

        const pctText = changePct === null
            ? "—"
            : `${changePct >= 0 ? "+" : ""}${changePct.toFixed(2)}%`;

        previousClose = close;

        return `
            <tr>
                <td>${escapeHtml(record.date)}</td>
                <td>${money(open)}</td>
                <td>${money(high)}</td>
                <td>${money(low)}</td>
                <td>${money(close)}</td>
                <td>${changeText}</td>
                <td>${pctText}</td>
            </tr>
        `;
    }).join("");

    $("historyBody").innerHTML = rows;

    const first = historicalRecords[0];
    const last = historicalRecords[historicalRecords.length - 1];

    const firstOpen = Number(first.open);
    const lastClose = Number(last.close);

    const overallChange = lastClose - firstOpen;

    const overallPct = firstOpen
        ? (overallChange / firstOpen) * 100
        : 0;

    show(
        "historySummary",

        metric("Trading days", data.total_trading_days) +
        metric("First opening price", money(firstOpen)) +
        metric("Last closing price", money(lastClose)) +
        metric("Overall change", money(overallChange)) +
        metric("Overall change %", overallPct.toFixed(2) + "%")
    );

    $("historyNote").textContent =
        `${currentStock} · ${months[Number(data.month) - 1]} ${data.year} · ` +
        `${data.total_trading_days} available trading sessions. ` +
        "Data from Yahoo Finance; not an exchange-certified live feed.";
}

// ---------------- DOWNLOAD PDF ----------------

function downloadHistoryPDF() {
    if (!historicalRecords.length) {
        alert("Please load historical records before downloading the PDF.");
        return;
    }

    if (!window.jspdf || !window.jspdf.jsPDF) {
        alert("PDF library could not load. Check your internet connection.");
        return;
    }

    const { jsPDF } = window.jspdf;

    const doc = new jsPDF({
        orientation: "landscape",
        unit: "mm",
        format: "a4"
    });

    const year = selectedHistoryYear;

    const monthName =
        months[Number(selectedHistoryMonth) - 1];

    const first = historicalRecords[0];
    const last = historicalRecords[historicalRecords.length - 1];

    const firstOpen = Number(first.open);
    const lastClose = Number(last.close);

    const overallChange = lastClose - firstOpen;

    const overallPct = firstOpen
        ? (overallChange / firstOpen) * 100
        : 0;

    const pageWidth = doc.internal.pageSize.getWidth();

    function header() {
        doc.setFillColor(35, 16, 54);
        doc.rect(0, 0, pageWidth, 35, "F");

        doc.setTextColor(255, 255, 255);
        doc.setFontSize(21);
        doc.setFont("helvetica", "bold");

        doc.text("MARKETPULSE", 14, 15);

        doc.setFontSize(10);
        doc.setFont("helvetica", "normal");

        doc.text("DAILY STOCK HISTORY REPORT", 14, 23);

        doc.setFontSize(11);

        doc.text(
            `${currentStock} | ${monthName} ${year}`,
            pageWidth - 14,
            19,
            { align: "right" }
        );
    }

    header();

    doc.setTextColor(50, 40, 60);
    doc.setFontSize(11);
    doc.setFont("helvetica", "bold");

    doc.text("REPORT SUMMARY", 14, 45);

    doc.setFontSize(9);
    doc.setFont("helvetica", "normal");

    const summary = [
        `First Opening Price: ${money(firstOpen)}`,
        `Last Closing Price: ${money(lastClose)}`,
        `Overall Change: ${money(overallChange)}`,
        `Overall Change: ${overallPct.toFixed(2)}%`,
        `Total Trading Days: ${historicalRecords.length}`
    ];

    summary.forEach((item, i) => {
        doc.text(
            item,
            14 + (i % 3) * 90,
            54 + Math.floor(i / 3) * 7
        );
    });

    let y = 73;

    const columns = [
        "Date", "Open (INR)", "High (INR)",
        "Low (INR)", "Close (INR)",
        "Change (INR)", "Change (%)"
    ];

    const widths = [38, 35, 35, 35, 35, 38, 35];

    function drawTableHeader() {
        let x = 10;

        doc.setFillColor(74, 39, 99);
        doc.rect(10, y, pageWidth - 20, 9, "F");

        doc.setTextColor(255, 255, 255);
        doc.setFont("helvetica", "bold");
        doc.setFontSize(8);

        columns.forEach((column, i) => {
            doc.text(column, x + 2, y + 6);
            x += widths[i];
        });

        y += 9;
    }

    drawTableHeader();

    let previousClose = null;

    historicalRecords.forEach(record => {
        if (y > 185) {
            doc.addPage();
            header();

            y = 45;
            drawTableHeader();
        }

        const close = Number(record.close);

        const change = previousClose === null
            ? null
            : close - previousClose;

        const changePct =
            previousClose === null || previousClose === 0
                ? null
                : (change / previousClose) * 100;

        const values = [
            record.date,
            money(record.open),
            money(record.high),
            money(record.low),
            money(record.close),
            change === null ? "—" : money(change),
            changePct === null ? "—" : changePct.toFixed(2) + "%"
        ];

        previousClose = close;

        let x = 10;

        doc.setFont("helvetica", "normal");
        doc.setFontSize(8);
        doc.setTextColor(55, 45, 65);

        if (Math.round(y) % 2 === 0) {
            doc.setFillColor(246, 241, 250);
            doc.rect(10, y, pageWidth - 20, 8, "F");
        }

        values.forEach((value, i) => {
            doc.text(String(value), x + 2, y + 5.5);
            x += widths[i];
        });

        y += 8;
    });

    const pageCount = doc.internal.getNumberOfPages();

    for (let i = 1; i <= pageCount; i++) {
        doc.setPage(i);

        doc.setFontSize(8);
        doc.setTextColor(120, 110, 130);

        doc.text(
            "Source: Yahoo Finance via yfinance | Historical data may be delayed or incomplete.",
            14,
            200
        );

        doc.text(
            `Page ${i} of ${pageCount}`,
            pageWidth - 14,
            200,
            { align: "right" }
        );
    }

    doc.save(
        `MarketPulse_${currentStock}_${year}_${monthName}.pdf`
    );
}

// ---------------- COMPARISON ----------------

$("compare").onclick = async () => {
    try {
        let d = await api("/compare", {
            method: "POST",

            body: JSON.stringify({
                symbols: symbols("compareSymbols")
            })
        });

        show(
            "comparison",

            d.comparison.map(x =>
                `<div class="item">
                    <b>${escapeHtml(x.symbol)}</b> ·
                    return ${x.period_return_pct}% ·
                    volatility ${x.annualized_volatility_pct}% ·
                    drawdown ${x.max_drawdown_pct}%
                </div>`
            ).join("") +

            `<p class="muted">${escapeHtml(d.note)}</p>`
        );

    } catch (e) {
        fail("comparison", e);
    }
};

// ---------------- CLUSTERING ----------------

$("cluster").onclick = async () => {
    try {
        let d = await api("/clustering", {
            method: "POST",

            body: JSON.stringify({
                symbols: symbols("clusterSymbols")
            })
        });

        show(
            "clustering",

            d.clusters.map(x =>
                `<div class="item">
                    <b>${escapeHtml(x.symbol)}</b> ·
                    Group ${x.cluster + 1} ·
                    return ${x.return_pct}% ·
                    volatility ${x.volatility_pct}%
                </div>`
            ).join("") +

            `<p class="muted">${escapeHtml(d.method)}</p>`
        );

    } catch (e) {
        fail("clustering", e);
    }
};

// ---------------- PORTFOLIO ----------------

async function portfolio() {
    try {
        let d = await api("/portfolio");

        show(
            "portfolio",

            metric("Market value", money(d.market_value)) +
            metric("Invested", money(d.invested)) +
            metric("P/L", money(d.pnl)) +

            d.holdings.map(x =>
                `<div class="item">
                    ${escapeHtml(x.symbol)}:
                    ${x.quantity} units ·

                    ${escapeHtml(x.error || ("P/L " + money(x.pnl)))}

                    <button onclick="removeHolding(${Number(x.id)})">
                        Remove
                    </button>
                </div>`
            ).join("") +

            `<p class="muted">${escapeHtml(d.note)}</p>`
        );

    } catch (e) {
        fail("portfolio", e);
    }
}

window.removeHolding = async id => {
    try {
        await api("/portfolio/" + id, {
            method: "DELETE"
        });

        portfolio();

    } catch (e) {
        fail("portfolio", e);
    }
};

$("addHolding").onclick = async () => {
    try {
        await api("/portfolio", {
            method: "POST",

            body: JSON.stringify({
                symbol: $("holdingSymbol").value,
                quantity: Number($("quantity").value),
                avg_price: Number($("avgPrice").value)
            })
        });

        portfolio();

    } catch (e) {
        fail("portfolio", e);
    }
};

// ---------------- AI ASSISTANT ----------------

$("ask").onclick = async () => {
    try {
        let d = await api("/chat", {
            method: "POST",

            body: JSON.stringify({
                symbol: currentStock || $("symbol").value,
                question: $("question").value
            })
        });

        show(
            "answer",

            escapeHtml(d.answer) +
            "\n\n" +
            escapeHtml(d.disclaimer)
        );

    } catch (e) {
        fail("answer", e);
    }
};

// ---------------- EVENT LISTENERS ----------------

setupStockSearch();

$("load").onclick = load;

$("symbol").addEventListener("keydown", e => {
    if (e.key === "Enter") {
        e.preventDefault();

        const firstSuggestion =
            $("stockSuggestions").querySelector("[data-symbol]");

        if (firstSuggestion) {
            firstSuggestion.click();
        } else {
            load();
        }
    }

    if (e.key === "Escape") {
        $("stockSuggestions").classList.remove("show");
    }
});

$("period").onchange = load;

$("historyYear").onchange = () => {
    populateMonths();

    historicalRecords = [];

    $("downloadPDF").disabled = true;

    $("historyBody").innerHTML =
        `<tr><td colspan="7">Select a month.</td></tr>`;

    show("historySummary", "Now select a month.");
};

$("loadHistory").onclick = loadHistory;

$("downloadPDF").onclick = downloadHistoryPDF;

// ---------------- START APPLICATION ----------------

$("downloadPDF").disabled = true;

load();
portfolio();
