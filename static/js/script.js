
// ============================================================
// PETROVISION - COMPLETE JAVASCRIPT
// Dashboard, Products, India Market, Global Market and Sidebar
// ============================================================

document.addEventListener("DOMContentLoaded", function () {

    // ========================================================
    // COMMON HELPER FUNCTIONS
    // ========================================================

    function parseJSON(value, fallback = []) {
        try {
            if (value === null || value === undefined || value === "") {
                return fallback;
            }

            return JSON.parse(value);

        } catch (error) {
            console.error("JSON parsing error:", error);
            return fallback;
        }
    }

    function parseDate(value) {
        if (!value) return null;

        const parts = String(value).split("-");

        if (parts.length === 3 && parts[0].length <= 2) {
            const date = new Date(
                Number(parts[2]),
                Number(parts[1]) - 1,
                Number(parts[0])
            );

            return Number.isNaN(date.getTime()) ? null : date;
        }

        const date = new Date(value);

        return Number.isNaN(date.getTime()) ? null : date;
    }

    function formatMonth(date) {
        return date.toLocaleDateString("en-IN", {
            month: "short",
            year: "numeric"
        });
    }

    function getChartInstance(canvas) {
        if (!canvas || typeof Chart === "undefined") {
            return null;
        }

        return Chart.getChart(canvas);
    }

    function destroyChart(canvas) {
        const existing = getChartInstance(canvas);

        if (existing) {
            existing.destroy();
        }
    }

    function validPrice(value) {
        if (
            value === null ||
            value === undefined ||
            value === ""
        ) {
            return null;
        }

        const price = Number(value);

        return Number.isFinite(price) && price > 0
            ? price
            : null;
    }


    // ========================================================
    // 1. PRODUCT SEARCH, CATEGORY FILTER AND SORTING
    // ========================================================

    const productSearch =
        document.getElementById("productSearch");

    const categoryFilter =
        document.getElementById("categoryFilter");

    const sortProducts =
        document.getElementById("sortProducts");

    const productList =
        document.getElementById("productList");

    function updateProducts() {

        if (!productList) return;

        const cards = Array.from(
            productList.querySelectorAll(".product-card")
        );

        const searchText = productSearch
            ? productSearch.value.trim().toLowerCase()
            : "";

        const selectedCategory = categoryFilter
            ? categoryFilter.value
            : "all";

        const sortValue = sortProducts
            ? sortProducts.value
            : "default";

        let visibleCount = 0;

        cards.forEach(function (card) {

            const name = (
                card.dataset.name ||
                card.textContent ||
                ""
            ).toLowerCase();

            const category = card.dataset.category || "";

            const matchesSearch =
                name.includes(searchText);

            const matchesCategory =
                selectedCategory === "all" ||
                category.toLowerCase() ===
                selectedCategory.toLowerCase();

            const visible =
                matchesSearch && matchesCategory;

            card.style.display = visible ? "" : "none";

            if (visible) {
                visibleCount++;
            }
        });

        if (sortValue === "az" || sortValue === "za") {

            cards.sort(function (a, b) {

                const nameA =
                    (a.dataset.name || "").toLowerCase();

                const nameB =
                    (b.dataset.name || "").toLowerCase();

                return sortValue === "az"
                    ? nameA.localeCompare(nameB)
                    : nameB.localeCompare(nameA);
            });

            cards.forEach(function (card) {
                productList.appendChild(card);
            });
        }

        let noResults =
            document.getElementById("noProductsFound");

        if (!noResults) {

            noResults = document.createElement("p");

            noResults.id = "noProductsFound";

            noResults.textContent =
                "No matching products found.";

            noResults.style.textAlign = "center";
            noResults.style.padding = "25px";
            noResults.style.display = "none";

            productList.parentElement.appendChild(noResults);
        }

        noResults.style.display =
            visibleCount === 0 ? "block" : "none";
    }

    if (productSearch) {
        productSearch.addEventListener("input", updateProducts);
    }

    if (categoryFilter) {
        categoryFilter.addEventListener("change", updateProducts);
    }

    if (sortProducts) {
        sortProducts.addEventListener("change", updateProducts);
    }

    if (productList) {
        updateProducts();
    }


    // ========================================================
    // 2. DASHBOARD - BRENT AND WTI HISTORICAL PRICE CHART
    // ========================================================

    const dashboardCanvas =
        document.getElementById("priceChart");

    if (dashboardCanvas) {

        if (typeof Chart === "undefined") {

            console.error("Chart.js is not loaded.");

        } else {

            // Read chart data from HTML attributes.

            const labels = parseJSON(
                dashboardCanvas.getAttribute("data-labels"),
                []
            );

            const brentPrices = parseJSON(
                dashboardCanvas.getAttribute("data-brent-prices"),
                []
            );

            const wtiPrices = parseJSON(
                dashboardCanvas.getAttribute("data-wti-prices"),
                []
            );

            // Backward compatibility with older HTML.

            const oldPrices = parseJSON(
                dashboardCanvas.getAttribute("data-prices"),
                []
            );

            const chartTitle =
                dashboardCanvas.getAttribute("data-title") ||
                "Crude Oil Price History";

            const note =
                document.getElementById("dashboardChartNote");

            console.log("DASHBOARD CHART DATA");
            console.log("Labels:", labels);
            console.log("Brent prices:", brentPrices);
            console.log("WTI prices:", wtiPrices);

            console.log(
                "Brent records:",
                brentPrices.length
            );

            console.log(
                "WTI records:",
                wtiPrices.length
            );

            // Benchmark selector.

            const benchmarkSelector =
                document.getElementById("dashboardBenchmark");

            // Date-range selector.

            const priceDateFilter =
                document.getElementById("priceDateFilter");

            // Create datasets.

            function createDashboardDataset(name, prices) {

                return {
                    label: name,

                    data: prices.map(validPrice),

                    borderWidth: 3,
                    tension: 0.35,
                    fill: false,
                    spanGaps: true,

                    pointRadius: 3,
                    pointHoverRadius: 7,

                    borderColor: name === "Brent"
                        ? "#20c6c8"
                        : "#f59e0b",

                    backgroundColor: name === "Brent"
                        ? "rgba(32, 198, 200, 0.12)"
                        : "rgba(245, 158, 11, 0.12)"
                };
            }


            // Build dashboard chart.

            function buildDashboardChart() {

                // Destroy previous chart before rebuilding.

                destroyChart(dashboardCanvas);

                const selectedBenchmark =
                    benchmarkSelector
                        ? benchmarkSelector.value
                        : "both";

                const selectedRange =
                    priceDateFilter
                        ? priceDateFilter.value
                        : "all";

                // Determine which records should be displayed.

                let startIndex = 0;

                if (selectedRange !== "all") {

                    const recordCount =
                        Number(selectedRange);

                    if (
                        Number.isFinite(recordCount) &&
                        recordCount > 0
                    ) {

                        startIndex = Math.max(
                            0,
                            labels.length - recordCount
                        );
                    }
                }

                // Filter labels and prices together.

                const filteredLabels =
                    labels.slice(startIndex);

                const filteredBrentPrices =
                    brentPrices.slice(startIndex);

                const filteredWtiPrices =
                    wtiPrices.slice(startIndex);

                const filteredOldPrices =
                    oldPrices.slice(startIndex);

                const datasets = [];

                // Brent dataset.

                if (
                    selectedBenchmark === "brent" ||
                    selectedBenchmark === "both"
                ) {

                    if (brentPrices.length > 0) {

                        datasets.push(
                            createDashboardDataset(
                                "Brent",
                                filteredBrentPrices
                            )
                        );
                    }
                }

                // WTI dataset.

                if (
                    selectedBenchmark === "wti" ||
                    selectedBenchmark === "both"
                ) {

                    if (wtiPrices.length > 0) {

                        datasets.push(
                            createDashboardDataset(
                                "WTI",
                                filteredWtiPrices
                            )
                        );
                    }
                }

                // Older single-price chart compatibility.

                if (
                    datasets.length === 0 &&
                    oldPrices.length > 0 &&
                    brentPrices.length === 0 &&
                    wtiPrices.length === 0
                ) {

                    datasets.push(
                        createDashboardDataset(
                            chartTitle,
                            filteredOldPrices
                        )
                    );
                }

                // Check whether chart has valid data.

                const hasData = datasets.some(
                    function (dataset) {

                        return dataset.data.some(
                            function (value) {
                                return value !== null;
                            }
                        );
                    }
                );

                if (!filteredLabels.length || !hasData) {

                    if (note) {
                        note.textContent =
                            "No historical price records are available for this selection.";
                    }

                    console.warn(
                        "Dashboard chart has no usable data."
                    );

                    return;
                }

                // Update information below chart.

                if (note) {

                    note.textContent =
                        "Displaying " +
                        filteredLabels.length +
                        " historical records. " +
                        "Brent and WTI prices are shown in USD per barrel.";
                }

                // Create chart.

                try {

                    new Chart(dashboardCanvas, {

                        type: "line",

                        data: {
                            labels: filteredLabels,
                            datasets: datasets
                        },

                        options: {

                            responsive: true,

                            maintainAspectRatio: false,

                            animation: false,

                            interaction: {
                                intersect: false,
                                mode: "index"
                            },

                            plugins: {

                                legend: {
                                    display: true,
                                    position: "top"
                                },

                                tooltip: {

                                    callbacks: {

                                        label: function (context) {

                                            const value =
                                                context.parsed.y;

                                            if (
                                                value === null ||
                                                value === undefined
                                            ) {

                                                return (
                                                    context.dataset.label +
                                                    ": No record"
                                                );
                                            }

                                            return (
                                                context.dataset.label +
                                                ": $" +
                                                Number(value).toFixed(2)
                                            );
                                        }
                                    }
                                }
                            },

                            scales: {

                                x: {

                                    title: {
                                        display: true,
                                        text: "Recorded Date"
                                    }
                                },

                                y: {

                                    beginAtZero: false,

                                    title: {
                                        display: true,
                                        text: "Price (USD per barrel)"
                                    }
                                }
                            }
                        }
                    });

                    console.log(
                        "Dashboard Brent/WTI chart initialized successfully."
                    );

                    console.log(
                        "Selected date range:",
                        selectedRange
                    );

                    console.log(
                        "Selected benchmark:",
                        selectedBenchmark
                    );

                } catch (error) {

                    console.error(
                        "Dashboard chart initialization failed:",
                        error
                    );
                }
            }


            // Listen for benchmark selection.

            if (benchmarkSelector) {

                benchmarkSelector.addEventListener(
                    "change",
                    buildDashboardChart
                );
            }


            // Listen for date-range selection.

            if (priceDateFilter) {

                priceDateFilter.addEventListener(
                    "change",
                    buildDashboardChart
                );
            }


            // Initialize dashboard chart once.

            buildDashboardChart();
        }
    }


    // ========================================================
    // 3. INDIA VS GLOBAL COMPARISON CHART
    // ========================================================

    const comparisonCanvas =
        document.getElementById("comparisonChart");

    if (
        comparisonCanvas &&
        typeof Chart !== "undefined"
    ) {

        destroyChart(comparisonCanvas);

        new Chart(comparisonCanvas, {

            type: "bar",

            data: {

                labels: [
                    "Crude Oil",
                    "Diesel",
                    "Petrol"
                ],

                datasets: [

                    {
                        label: "India",
                        data: [85, 95, 102],
                        borderWidth: 1
                    },

                    {
                        label: "Global",
                        data: [78, 82, 88],
                        borderWidth: 1
                    }
                ]
            },

            options: {

                responsive: true,

                maintainAspectRatio: false,

                animation: false,

                plugins: {
                    legend: {
                        position: "top"
                    }
                },

                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            }
        });
    }


    // ========================================================
    // 4. GLOBAL MARKET HISTORICAL CHART
    // ========================================================

    const globalCanvas =
        document.getElementById("globalChart");

    if (
        globalCanvas &&
        typeof Chart !== "undefined"
    ) {

        const wtiDates = parseJSON(
            globalCanvas.dataset.wtiDates,
            []
        );

        const brentDates = parseJSON(
            globalCanvas.dataset.brentDates,
            []
        );

        const dubaiDates = parseJSON(
            globalCanvas.dataset.dubaiDates,
            []
        );

        const wtiPrices = parseJSON(
            globalCanvas.dataset.wti,
            []
        );

        const brentPrices = parseJSON(
            globalCanvas.dataset.brent,
            []
        );

        const dubaiPrices = parseJSON(
            globalCanvas.dataset.dubai,
            []
        );

        const dateRange =
            document.getElementById("dateRange");

        const chartType =
            document.getElementById("chartType");


        function buildGlobalChart() {

            const allRecords = [];

            function addRecords(dates, prices, name) {

                dates.forEach(function (date, index) {

                    const parsedDate = parseDate(date);

                    const price = validPrice(prices[index]);

                    if (parsedDate && price !== null) {

                        allRecords.push({
                            date: parsedDate,
                            label: date,
                            name: name,
                            price: price
                        });
                    }
                });
            }

            addRecords(wtiDates, wtiPrices, "WTI");

            addRecords(brentDates, brentPrices, "Brent");

            addRecords(dubaiDates, dubaiPrices, "Dubai");

            if (allRecords.length === 0) {

                console.warn(
                    "No global market chart records found."
                );

                return;
            }

            allRecords.sort(
                (a, b) => a.date - b.date
            );

            const uniqueDates = Array.from(
                new Set(
                    allRecords.map(record => record.label)
                )
            );

            const selectedRange =
                dateRange ? dateRange.value : "all";

            let filteredDates = uniqueDates;

            if (selectedRange !== "all") {

                const latestDate = Math.max(
                    ...allRecords.map(
                        record => record.date.getTime()
                    )
                );

                const days = {
                    "1day": 1,
                    "7days": 7,
                    "30days": 30,
                    "6months": 183,
                    "1year": 365
                }[selectedRange];

                if (days) {

                    const startDate =
                        latestDate -
                        days * 24 * 60 * 60 * 1000;

                    filteredDates = uniqueDates.filter(
                        function (label) {

                            const date = parseDate(label);

                            return (
                                date &&
                                date.getTime() >= startDate
                            );
                        }
                    );
                }
            }

            const dateIndexes = new Map();

            filteredDates.forEach(
                function (date, index) {
                    dateIndexes.set(date, index);
                }
            );

            function createDataset(name, dates, prices) {

                const values =
                    new Array(filteredDates.length).fill(null);

                dates.forEach(function (date, index) {

                    const targetIndex =
                        dateIndexes.get(date);

                    const price =
                        validPrice(prices[index]);

                    if (
                        targetIndex !== undefined &&
                        price !== null
                    ) {

                        values[targetIndex] = price;
                    }
                });

                return {
                    label: name,
                    data: values,
                    spanGaps: true,
                    tension: 0.3,
                    borderWidth: 2
                };
            }

            const selectedType =
                chartType ? chartType.value : "line";

            const datasets = [

                createDataset(
                    "WTI",
                    wtiDates,
                    wtiPrices
                ),

                createDataset(
                    "Brent",
                    brentDates,
                    brentPrices
                ),

                createDataset(
                    "Dubai",
                    dubaiDates,
                    dubaiPrices
                )
            ];

            destroyChart(globalCanvas);

            new Chart(globalCanvas, {

                type: selectedType,

                data: {
                    labels: filteredDates,
                    datasets: datasets
                },

                options: {

                    responsive: true,

                    maintainAspectRatio: false,

                    animation: false,

                    interaction: {
                        intersect: false,
                        mode: "index"
                    },

                    plugins: {
                        legend: {
                            position: "top"
                        }
                    },

                    scales: {

                        x: {
                            title: {
                                display: true,
                                text: "Date"
                            }
                        },

                        y: {
                            beginAtZero: false,
                            title: {
                                display: true,
                                text: "Price"
                            }
                        }
                    }
                }
            });
        }

        if (dateRange) {
            dateRange.addEventListener(
                "change",
                buildGlobalChart
            );
        }

        if (chartType) {
            chartType.addEventListener(
                "change",
                buildGlobalChart
            );
        }

        buildGlobalChart();
    }


    // ========================================================
    // 5. INDIA MARKET HISTORICAL PRICE CHART
    // ========================================================

    const indiaCanvas =
        document.getElementById("indiaChart");

    if (
        indiaCanvas &&
        typeof Chart !== "undefined"
    ) {

        const indiaLabels = parseJSON(
            indiaCanvas.dataset.labels,
            []
        );

        const cityChartData = parseJSON(
            indiaCanvas.dataset.cityData,
            {}
        );

        const cityFilter =
            document.getElementById("cityFilter");

        const fuelFilter =
            document.getElementById("fuelFilter");

        const dateFilter =
            document.getElementById("dateFilter");

        const lineChartBtn =
            document.getElementById("lineChartBtn");

        const barChartBtn =
            document.getElementById("barChartBtn");

        let indiaChartType = "line";


        function normalizeCityData(fuel) {

            const fuelData =
                cityChartData[fuel] || {};

            if (Array.isArray(fuelData)) {

                const result = {};

                fuelData.forEach(function (item) {

                    if (!item || !item.city) return;

                    result[item.city] =
                        item.prices ||
                        item.values ||
                        item.data ||
                        [];
                });

                return result;
            }

            return fuelData;
        }


        function getDateIndexes() {

            const selectedRange =
                dateFilter ? dateFilter.value : "all";

            if (selectedRange === "all") {

                return indiaLabels.map(
                    (label, index) => index
                );
            }

            const days = Number(selectedRange);

            if (
                !Number.isFinite(days) ||
                days <= 0
            ) {

                return indiaLabels.map(
                    (label, index) => index
                );
            }

            const parsedDates =
                indiaLabels.map(parseDate);

            const validDates =
                parsedDates.filter(Boolean);

            if (validDates.length === 0) {

                return indiaLabels.map(
                    (label, index) => index
                );
            }

            const latestDate = Math.max(
                ...validDates.map(
                    date => date.getTime()
                )
            );

            const startDate =
                latestDate -
                days * 24 * 60 * 60 * 1000;

            return parsedDates
                .map(function (date, index) {

                    return (
                        date &&
                        date.getTime() >= startDate
                    )
                        ? index
                        : null;
                })
                .filter(index => index !== null);
        }


        function getMonthlyAverage(labels, values) {

            const monthly = {};

            labels.forEach(function (label, index) {

                const date = parseDate(label);

                const price = validPrice(values[index]);

                if (!date || price === null) return;

                const key =
                    date.getFullYear() +
                    "-" +
                    String(
                        date.getMonth() + 1
                    ).padStart(2, "0");

                if (!monthly[key]) {

                    monthly[key] = {
                        total: 0,
                        count: 0,
                        date: date
                    };
                }

                monthly[key].total += price;

                monthly[key].count++;
            });

            const sortedKeys =
                Object.keys(monthly).sort();

            return {

                labels: sortedKeys.map(
                    key => formatMonth(monthly[key].date)
                ),

                values: sortedKeys.map(
                    key =>
                        monthly[key].total /
                        monthly[key].count
                )
            };
        }


        function getCityValues(cityData, city) {

            const cityValues = cityData[city];

            if (Array.isArray(cityValues)) {

                return cityValues.map(
                    function (item) {

                        if (
                            item &&
                            typeof item === "object"
                        ) {

                            return validPrice(item.price);
                        }

                        return validPrice(item);
                    }
                );
            }

            return [];
        }


        function updateIndiaChart() {

            const selectedCity =
                cityFilter ? cityFilter.value : "all";

            const selectedFuel =
                fuelFilter
                    ? fuelFilter.value.toLowerCase()
                    : "all";

            const dateIndexes = getDateIndexes();

            const selectedLabels = dateIndexes.map(
                index => indiaLabels[index]
            );

            const fuels =
                selectedFuel === "all"
                    ? ["petrol", "diesel"]
                    : [selectedFuel];

            const datasets = [];

            fuels.forEach(function (fuel) {

                const cityData =
                    normalizeCityData(fuel);

                Object.keys(cityData).forEach(
                    function (city) {

                        if (
                            selectedCity !== "all" &&
                            selectedCity !== city
                        ) {
                            return;
                        }

                        const allValues =
                            getCityValues(cityData, city);

                        const selectedValues =
                            dateIndexes.map(
                                index => allValues[index] ?? null
                            );

                        datasets.push({

                            label:
                                city +
                                " " +
                                fuel.charAt(0).toUpperCase() +
                                fuel.slice(1),

                            data: selectedValues,

                            borderWidth: 2,
                            tension: 0.3,
                            fill: false,
                            pointRadius: 2
                        });
                    }
                );
            });

            let finalLabels = selectedLabels;

            if (
                indiaChartType === "bar" &&
                dateFilter &&
                ["all", "180", "365"].includes(dateFilter.value)
            ) {

                const monthlyDatasets = [];

                datasets.forEach(function (dataset) {

                    const monthly = getMonthlyAverage(
                        selectedLabels,
                        dataset.data
                    );

                    monthlyDatasets.push({

                        label: dataset.label,

                        data: monthly.values,

                        borderWidth: 1
                    });

                    finalLabels = monthly.labels;
                });

                datasets.length = 0;

                datasets.push(...monthlyDatasets);
            }

            destroyChart(indiaCanvas);

            new Chart(indiaCanvas, {

                type: indiaChartType,

                data: {
                    labels: finalLabels,
                    datasets: datasets
                },

                options: {

                    responsive: true,

                    maintainAspectRatio: false,

                    animation: false,

                    interaction: {
                        intersect: false,
                        mode: "index"
                    },

                    plugins: {

                        legend: {
                            position: "top"
                        },

                        tooltip: {
                            enabled: true
                        }
                    },

                    scales: {

                        x: {
                            title: {
                                display: true,
                                text: "Recorded Date"
                            }
                        },

                        y: {

                            beginAtZero: false,

                            title: {
                                display: true,
                                text: "Price (INR per litre)"
                            }
                        }
                    }
                }
            });
        }


        if (cityFilter) {
            cityFilter.addEventListener(
                "change",
                updateIndiaChart
            );
        }

        if (fuelFilter) {
            fuelFilter.addEventListener(
                "change",
                updateIndiaChart
            );
        }

        if (dateFilter) {
            dateFilter.addEventListener(
                "change",
                updateIndiaChart
            );
        }

        if (lineChartBtn) {

            lineChartBtn.addEventListener(
                "click",
                function () {

                    indiaChartType = "line";

                    updateIndiaChart();
                }
            );
        }

        if (barChartBtn) {

            barChartBtn.addEventListener(
                "click",
                function () {

                    indiaChartType = "bar";

                    updateIndiaChart();
                }
            );
        }

        if (indiaLabels.length > 0) {
            updateIndiaChart();
        }
    }


    // ========================================================
    // 6. PETROL AND DIESEL CITY COMPARISON CHARTS
    // ========================================================

    // These charts are initialized by prices.html.
    // Do not initialize them again here.


    // ========================================================
    // 7. GLOBAL MARKET TABLE SEARCH
    // ========================================================

    const globalSearch =
        document.getElementById("globalSearch");

    if (globalSearch) {

        globalSearch.addEventListener(
            "input",
            function () {

                const searchText =
                    globalSearch.value.trim().toLowerCase();

                const tables =
                    document.querySelectorAll(
                        ".comparison-table"
                    );

                tables.forEach(function (table) {

                    const rows =
                        table.querySelectorAll("tbody tr");

                    rows.forEach(function (row) {

                        const text =
                            row.textContent.toLowerCase();

                        row.style.display =
                            text.includes(searchText)
                                ? ""
                                : "none";
                    });
                });
            }
        );
    }


    // ========================================================
    // 8. GLOBAL MARKET TABLE CSV EXPORT
    // ========================================================

    const downloadGlobalCSV =
        document.getElementById("downloadGlobalCSV");

    if (downloadGlobalCSV) {

        downloadGlobalCSV.addEventListener(
            "click",
            function () {

                const table =
                    document.getElementById(
                        "globalMarketTable"
                    );

                if (!table) {

                    alert(
                        "Global market table was not found."
                    );

                    return;
                }

                const rows = Array.from(
                    table.querySelectorAll("tr")
                );

                const csv = rows.map(
                    function (row) {

                        const cells = Array.from(
                            row.querySelectorAll("th, td")
                        );

                        return cells.map(
                            function (cell) {

                                const value =
                                    cell.innerText
                                        .replace(/"/g, '""')
                                        .trim();

                                return '"' + value + '"';
                            }
                        ).join(",");
                    }
                ).join("\n");

                const blob = new Blob(
                    [csv],
                    {
                        type: "text/csv;charset=utf-8;"
                    }
                );

                const url =
                    URL.createObjectURL(blob);

                const link =
                    document.createElement("a");

                link.href = url;

                link.download =
                    "PetroVision_Global_Market.csv";

                document.body.appendChild(link);

                link.click();

                document.body.removeChild(link);

                URL.revokeObjectURL(url);
            }
        );
    }


    // ========================================================
    // 9. RESPONSIVE SIDEBAR
    // ========================================================

    const sidebar =
        document.getElementById("sidebar");

    const sidebarToggle =
        document.getElementById("sidebarToggle");

    const sidebarOverlay =
        document.getElementById("sidebarOverlay");


    function openSidebar() {

        if (!sidebar) return;

        sidebar.classList.add("active");

        if (sidebarOverlay) {
            sidebarOverlay.classList.add("active");
        }

        document.body.classList.add("sidebar-open");
    }


    function closeSidebar() {

        if (!sidebar) return;

        sidebar.classList.remove("active");

        if (sidebarOverlay) {
            sidebarOverlay.classList.remove("active");
        }

        document.body.classList.remove("sidebar-open");
    }


    if (sidebarToggle) {

        sidebarToggle.addEventListener(
            "click",
            function () {

                if (
                    sidebar &&
                    sidebar.classList.contains("active")
                ) {

                    closeSidebar();

                } else {

                    openSidebar();
                }
            }
        );
    }

    if (sidebarOverlay) {
        sidebarOverlay.addEventListener(
            "click",
            closeSidebar
        );
    }

    document.addEventListener(
        "keydown",
        function (event) {

            if (event.key === "Escape") {
                closeSidebar();
            }
        }
    );

    if (sidebar) {

        const sidebarLinks =
            sidebar.querySelectorAll("a");

        sidebarLinks.forEach(function (link) {

            link.addEventListener(
                "click",
                function () {

                    if (window.innerWidth <= 768) {
                        closeSidebar();
                    }
                }
            );
        });
    }

    window.addEventListener(
        "resize",
        function () {

            if (window.innerWidth > 768) {
                closeSidebar();
            }
        }
    );


    // ========================================================
    // 10. ACTIVE SIDEBAR PAGE
    // ========================================================

    const currentPage =
        window.location.pathname;

    document.querySelectorAll("[data-page]").forEach(
        function (item) {

            const page =
                item.getAttribute("data-page");

            if (
                page &&
                currentPage.includes(page)
            ) {

                item.classList.add("active");

            } else {

                item.classList.remove("active");
            }
        }
    );


    // ========================================================
    // PETROVISION JAVASCRIPT INITIALIZATION COMPLETE
    // ========================================================

    console.log(
        "PetroVision JavaScript initialized successfully."
    );

});
// =============================================
// AUTOMATED MARKET TREND SUMMARY
// =============================================

document.addEventListener("DOMContentLoaded", function () {

    const canvas = document.getElementById("priceChart");

    if (!canvas) {
        return;
    }

    const dateFilter = document.getElementById("dashboardDateRange");
    const benchmarkFilter = document.getElementById("dashboardBenchmark");

    const brentTrend = document.getElementById("brentTrendSummary");
    const wtiTrend = document.getElementById("wtiTrendSummary");

    const brentDetail = document.getElementById("brentSummaryDetail");
    const wtiDetail = document.getElementById("wtiSummaryDetail");

    const benchmarkSummary = document.getElementById("benchmarkSummary");
    const benchmarkDetail = document.getElementById("benchmarkSummaryDetail");

    const recordsSummary = document.getElementById("recordsSummary");
    const recordsDetail = document.getElementById("recordsSummaryDetail");

    function readChartData(attribute) {
        try {
            return JSON.parse(canvas.getAttribute(attribute) || "[]");
        } catch (error) {
            console.error("Dashboard summary data error:", error);
            return [];
        }
    }

    const labels = readChartData("data-labels");
    const brentPrices = readChartData("data-brent-prices");
    const wtiPrices = readChartData("data-wti-prices");

    function getValidPrices(values) {
        return values
            .map((value, index) => ({
                value: value,
                index: index
            }))
            .filter(item =>
                item.value !== null &&
                item.value !== undefined &&
                item.value !== "" &&
                Number.isFinite(Number(item.value))
            )
            .map(item => ({
                value: Number(item.value),
                index: item.index
            }));
    }

    function formatPrice(value) {
        return "$" + value.toFixed(2);
    }

    function calculateTrend(values) {

        const valid = getValidPrices(values);

        if (valid.length < 2) {
            return {
                trend: "Insufficient data",
                detail: "More historical records are required."
            };
        }

        const first = valid[0].value;
        const last = valid[valid.length - 1].value;

        const difference = last - first;
        const percentage = first !== 0
            ? (difference / first) * 100
            : 0;

        let trend = "Stable";

        if (percentage > 0.1) {
            trend = "Increasing";
        } else if (percentage < -0.1) {
            trend = "Decreasing";
        }

        return {
            trend: trend,
            detail:
                "From " + formatPrice(first) +
                " to " + formatPrice(last) +
                " (" + (percentage > 0 ? "+" : "") +
                percentage.toFixed(2) + "%)"
        };
    }

    function updateSummary() {

        const selectedRange = dateFilter?.value || "30";

        let startIndex = 0;

        if (selectedRange !== "all") {
            const count = Number(selectedRange);

            if (Number.isFinite(count) && count > 0) {
                startIndex = Math.max(0, labels.length - count);
            }
        }

        const selectedLabels = labels.slice(startIndex);
        const selectedBrent = brentPrices.slice(startIndex);
        const selectedWti = wtiPrices.slice(startIndex);

        const brent = calculateTrend(selectedBrent);
        const wti = calculateTrend(selectedWti);

        brentTrend.textContent = brent.trend;
        brentDetail.textContent = brent.detail;

        wtiTrend.textContent = wti.trend;
        wtiDetail.textContent = wti.detail;

        const validBrent = getValidPrices(selectedBrent);
        const validWti = getValidPrices(selectedWti);

        if (validBrent.length && validWti.length) {

            const latestBrent = validBrent[validBrent.length - 1].value;
            const latestWti = validWti[validWti.length - 1].value;

            const difference = latestBrent - latestWti;

            benchmarkSummary.textContent =
                formatPrice(Math.abs(difference));

            benchmarkDetail.textContent =
                difference >= 0
                    ? "Brent is higher than WTI."
                    : "WTI is higher than Brent.";

        } else {

            benchmarkSummary.textContent = "Unavailable";
            benchmarkDetail.textContent =
                "Not enough matching price data.";
        }

        recordsSummary.textContent = selectedLabels.length;

        const firstDate = selectedLabels.length
            ? selectedLabels[0]
            : "N/A";

        const lastDate = selectedLabels.length
            ? selectedLabels[selectedLabels.length - 1]
            : "N/A";

        recordsDetail.textContent =
            "Period: " + firstDate + " to " + lastDate;
    }

    updateSummary();

    dateFilter?.addEventListener("change", updateSummary);
    benchmarkFilter?.addEventListener("change", updateSummary);

    console.log("Dashboard market trend summary initialized.");
});