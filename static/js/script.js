// =====================================================
// PETROVISION - COMPLETE JAVASCRIPT
// =====================================================


// =====================================================
// 1. PRODUCT SEARCH, FILTERING AND SORTING
// =====================================================

document.addEventListener("DOMContentLoaded", function () {

    console.log("PetroVision JavaScript loaded");

    const searchInput = document.getElementById("productSearch");
    const categorySelect = document.getElementById("categoryFilter");
    const sortSelect = document.getElementById("sortProducts");
    const productList = document.getElementById("productList");

    if (searchInput && categorySelect && sortSelect && productList) {

        const cards = Array.from(
            productList.querySelectorAll(".product-card")
        );

        // Create a no-results message
        let noResults = document.getElementById("noSearchResults");

        if (!noResults) {
            noResults = document.createElement("div");
            noResults.id = "noSearchResults";
            noResults.className = "no-products";
            noResults.innerHTML = `
                <h3>No Matching Products Found</h3>
                <p>Try another product name or category.</p>
            `;

            noResults.style.display = "none";
            productList.appendChild(noResults);
        }

        function updateProducts() {

            console.log("Product filter function is running");

            const searchText = searchInput.value
                .toLowerCase()
                .trim();

            const selectedCategory = categorySelect.value
                .toLowerCase()
                .trim();

            let visibleCount = 0;

            // Filter products
            cards.forEach(function (card) {

                const name = (card.dataset.name || "")
                    .toLowerCase()
                    .trim();

                const category = (card.dataset.category || "")
                    .toLowerCase()
                    .trim();

                const matchesName = name.includes(searchText);

                const matchesCategory =
                    selectedCategory === "" ||
                    selectedCategory === "all" ||
                    category === selectedCategory;

                const isVisible = matchesName && matchesCategory;

                card.style.display = isVisible ? "" : "none";

                if (isVisible) {
                    visibleCount++;
                }

            });

            // Sort products
            cards.sort(function (a, b) {

                const nameA = (a.dataset.name || "").toLowerCase();
                const nameB = (b.dataset.name || "").toLowerCase();

                if (sortSelect.value === "za") {
                    return nameB.localeCompare(nameA);
                }

                return nameA.localeCompare(nameB);

            });

            // Reorder cards without removing their event handlers
            cards.forEach(function (card) {
                productList.appendChild(card);
            });

            // Display no-results message
            noResults.style.display =
                visibleCount === 0 ? "block" : "none";

            console.log("Visible products:", visibleCount);

        }

        // Event listeners
        searchInput.addEventListener("input", updateProducts);

        categorySelect.addEventListener("change", updateProducts);

        sortSelect.addEventListener("change", updateProducts);

        // Initial setup
        updateProducts();

        console.log("Product filter initialized successfully");

    } else {

        console.log("Product filter elements not found on this page");

    }

});


// =====================================================
// 2. DASHBOARD PRICE CHART
// =====================================================

const priceCanvas = document.getElementById("priceChart");

if (priceCanvas && typeof Chart !== "undefined") {

    const existingPriceChart = Chart.getChart(priceCanvas);

    if (existingPriceChart) {
        existingPriceChart.destroy();
    }

    new Chart(priceCanvas, {

        type: "line",

        data: {

            labels: [
                "Monday",
                "Tuesday",
                "Wednesday",
                "Thursday",
                "Friday"
            ],

            datasets: [{

                label: "Sample Petroleum Price",

                data: [80, 85, 82, 90, 95],

                borderWidth: 3,

                tension: 0,

                pointRadius: 4,

                pointHoverRadius: 4,

                fill: false

            }]

        },

        options: {

            responsive: true,

            maintainAspectRatio: false,

            animation: false,

            animations: {

                colors: false,

                x: false,

                y: false

            },

            transitions: {

                active: {

                    animation: {
                        duration: 0
                    }

                }

            },

            plugins: {

                legend: {
                    display: true
                }

            }

        }

    });

    console.log("Dashboard price chart initialized successfully");

}


// =====================================================
// 3. INDIA VS GLOBAL COMPARISON CHART
// =====================================================

const comparisonCanvas = document.getElementById("comparisonChart");

if (comparisonCanvas && typeof Chart !== "undefined") {

    const existingComparisonChart = Chart.getChart(comparisonCanvas);

    if (existingComparisonChart) {
        existingComparisonChart.destroy();
    }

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
                    label: "India (₹)",
                    data: [6400, 90, 100]
                },

                {
                    label: "Global converted (₹)",
                    data: [6375, 85, 93.5]
                }

            ]

        },

        options: {
            responsive: true
        }

    });

}


// =====================================================
// 4. GLOBAL MARKET HISTORICAL PRICE TREND CHART
// =====================================================

const globalChartCanvas = document.getElementById("globalChart");

const dateRangeFilter = document.getElementById("dateRange");

const chartTypeFilter = document.getElementById("chartType");

if (globalChartCanvas && typeof Chart !== "undefined") {

    const existingGlobalChart = Chart.getChart(globalChartCanvas);

    if (existingGlobalChart) {
        existingGlobalChart.destroy();
    }

    // Read historical dates and prices safely
    function readChartData(value) {

        try {
            return JSON.parse(value || "[]");
        } catch (error) {
            console.error("Invalid chart data:", error);
            return [];
        }

    }

    const wtiDates = readChartData(globalChartCanvas.dataset.wtiDates);
    const brentDates = readChartData(globalChartCanvas.dataset.brentDates);
    const dubaiDates = readChartData(globalChartCanvas.dataset.dubaiDates);

    const wtiPrices = readChartData(globalChartCanvas.dataset.wti);
    const brentPrices = readChartData(globalChartCanvas.dataset.brent);
    const dubaiPrices = readChartData(globalChartCanvas.dataset.dubai);

    // Convert date strings
    function convertGlobalDate(date) {

        const [day, month, year] = date.split("-").map(Number);

        return new Date(year, month - 1, day);

    }

    // Find latest available market date
    const allGlobalDates = [
        ...wtiDates,
        ...brentDates,
        ...dubaiDates
    ];

    const latestGlobalDate = allGlobalDates.length

        ? new Date(
            Math.max(
                ...allGlobalDates.map(date =>
                    convertGlobalDate(date).getTime()
                )
            )
        )

        : new Date();
function filterGlobalDates(dates, prices, range) {

    if (range === "all") {
        return { dates, prices };
    }

    const rangeDays = {
        "1day": 1,
        "7days": 7,
        "30days": 30,
        "6months": 180,
        "1year": 365
    };

    const days = rangeDays[range];

    if (!days) {
        console.warn("Invalid date range:", range);
        return { dates: [], prices: [] };
    }

    const cutoffDate = new Date(latestGlobalDate);
    cutoffDate.setDate(cutoffDate.getDate() - days);

    const filteredDates = [];
    const filteredPrices = [];

    dates.forEach(function (date, index) {

        const recordedDate = convertGlobalDate(date);

        if (
            !isNaN(recordedDate.getTime()) &&
            recordedDate >= cutoffDate &&
            recordedDate <= latestGlobalDate
        ) {
            filteredDates.push(date);
            filteredPrices.push(prices[index]);
        }

    });

    return {
        dates: filteredDates,
        prices: filteredPrices
    };

}


    // Prepare chart data
    function prepareGlobalChartData(range) {

        const filteredWTI = filterGlobalDates(
            wtiDates, wtiPrices, range
        );

        const filteredBrent = filterGlobalDates(
            brentDates, brentPrices, range
        );

        const filteredDubai = filterGlobalDates(
            dubaiDates, dubaiPrices, range
        );

        const allDates = [

            ...new Set([
                ...filteredWTI.dates,
                ...filteredBrent.dates,
                ...filteredDubai.dates
            ])

        ].sort((a, b) =>
            convertGlobalDate(a) - convertGlobalDate(b)
        );

        function matchPrices(filtered) {

            const priceMap = {};

            filtered.dates.forEach(function (date, index) {
                priceMap[date] = filtered.prices[index];
            });

            return allDates.map(function (date) {

                return priceMap[date] !== undefined
                    ? priceMap[date]
                    : null;

            });

        }

        return {
            dates: allDates,
            wti: matchPrices(filteredWTI),
            brent: matchPrices(filteredBrent),
            dubai: matchPrices(filteredDubai)
        };

    }

    const initialRange = dateRangeFilter
        ? dateRangeFilter.value
        : "all";

    const initialData = prepareGlobalChartData(initialRange);

    const initialChartType = chartTypeFilter
        ? chartTypeFilter.value
        : "line";

    // Create Global Market Chart
    const globalChart = new Chart(globalChartCanvas, {

        type: initialChartType,

        data: {

            labels: initialData.dates,

            datasets: [

                {
                    label: "WTI Crude Oil (USD/barrel)",
                    data: initialData.wti,
                    borderWidth: 2,
                    tension: 0.3,
                    spanGaps: false
                },

                {
                    label: "Brent Crude Oil (USD/barrel)",
                    data: initialData.brent,
                    borderWidth: 2,
                    tension: 0.3,
                    spanGaps: false
                },

                {
                    label: "Dubai Crude Oil (USD/barrel)",
                    data: initialData.dubai,
                    borderWidth: 2,
                    tension: 0.3,
                    spanGaps: false
                }

            ]

        },

        options: {

            responsive: true,

            maintainAspectRatio: false,

            plugins: {

                legend: {
                    display: true
                },

                title: {
                    display: true,
                    text: "Global Crude Oil Historical Price Trends"
                }

            },

            scales: {

                y: {
                    title: {
                        display: true,
                        text: "Price (USD/barrel)"
                    }
                },

                x: {
                    title: {
                        display: true,
                        text: "Recorded Date"
                    }
                }

            }

        }

    });

    // Date range dropdown
    if (dateRangeFilter) {

        dateRangeFilter.addEventListener("change", function () {

            const filteredData = prepareGlobalChartData(this.value);

            globalChart.data.labels = filteredData.dates;

            globalChart.data.datasets[0].data = filteredData.wti;

            globalChart.data.datasets[1].data = filteredData.brent;

            globalChart.data.datasets[2].data = filteredData.dubai;

            globalChart.update();

            console.log("Global Market date filter updated:", this.value);

        });

    }

    // Chart type dropdown
    if (chartTypeFilter) {

        chartTypeFilter.addEventListener("change", function () {

            if (["line", "bar"].includes(this.value)) {

                globalChart.config.type = this.value;

                globalChart.update();

                console.log("Global Market chart type changed:", this.value);

            }

        });

    }

}


// =====================================================
// 5. INDIAN PETROLEUM HISTORICAL PRICE CHART
// =====================================================

const indiaCanvas = document.getElementById("indiaChart");

if (indiaCanvas && typeof Chart !== "undefined") {

    const existingIndiaChart = Chart.getChart(indiaCanvas);

    if (existingIndiaChart) {
        existingIndiaChart.destroy();
    }

    function readIndiaData(value) {

        try {
            return JSON.parse(value || "[]");
        } catch (error) {
            console.error("Invalid Indian market chart data:", error);
            return [];
        }

    }

    const petrolDates = readIndiaData(indiaCanvas.dataset.petrolDates);
    const petrolPrices = readIndiaData(indiaCanvas.dataset.petrolPrices);

    const dieselDates = readIndiaData(indiaCanvas.dataset.dieselDates);
    const dieselPrices = readIndiaData(indiaCanvas.dataset.dieselPrices);

    function convertIndiaDate(date) {

        const [day, month, year] = date.split("-").map(Number);

        return new Date(year, month - 1, day);

    }

    const indiaAllDates = [

        ...new Set([
            ...petrolDates,
            ...dieselDates
        ])

    ].sort((a, b) =>
        convertIndiaDate(a) - convertIndiaDate(b)
    );

    const petrolData = indiaAllDates.map(function (date) {

        const index = petrolDates.indexOf(date);

        return index !== -1 ? petrolPrices[index] : null;

    });

    const dieselData = indiaAllDates.map(function (date) {

        const index = dieselDates.indexOf(date);

        return index !== -1 ? dieselPrices[index] : null;

    });

    // Create Indian Market Chart
    new Chart(indiaCanvas, {

        type: "line",

        data: {

            labels: indiaAllDates,

            datasets: [

                {
                    label: "Petrol (INR/litre)",
                    data: petrolData,
                    borderWidth: 3,
                    tension: 0.3,
                    spanGaps: false
                },

                {
                    label: "Diesel (INR/litre)",
                    data: dieselData,
                    borderWidth: 3,
                    tension: 0.3,
                    spanGaps: false
                }

            ]

        },

        options: {

            responsive: true,

            maintainAspectRatio: false,

            plugins: {

                title: {
                    display: true,
                    text: "Indian Petrol and Diesel Price Trends"
                },

                legend: {
                    display: true
                }

            },

            scales: {

                y: {
                    title: {
                        display: true,
                        text: "Price (₹ per litre)"
                    }
                },

                x: {
                    title: {
                        display: true,
                        text: "Recorded Date"
                    }
                }

            }

        }

    });

}


// =====================================================
// 6. GLOBAL MARKET TABLE SEARCH
// =====================================================

document.addEventListener("DOMContentLoaded", function () {

    const searchInput = document.getElementById("globalSearch");

    const table = document.querySelector(".comparison-table");

    if (!searchInput || !table) {
        return;
    }

    searchInput.addEventListener("input", function () {

        const searchValue = this.value.toLowerCase().trim();

        const rows = table.querySelectorAll("tbody tr");

        rows.forEach(function (row) {

            const rowText = row.textContent.toLowerCase();

            row.style.display = rowText.includes(searchValue)
                ? ""
                : "none";

        });

    });

});


// =====================================================
// 7. GLOBAL MARKET TABLE CSV DOWNLOAD
// =====================================================

document.addEventListener("DOMContentLoaded", function () {

    const downloadButton = document.getElementById("downloadGlobalCSV");

    const table = document.querySelector(".comparison-table");

    if (!downloadButton || !table) {
        return;
    }

    downloadButton.addEventListener("click", function () {

        const rows = table.querySelectorAll("tr");

        const csvData = [];

        rows.forEach(function (row) {

            if (row.style.display === "none") {
                return;
            }

            const cells = row.querySelectorAll("th, td");

            const rowData = Array.from(cells).map(function (cell) {

                let text = cell.innerText.trim().replace(/\s+/g, " ");

                text = '"' + text.replace(/"/g, '""') + '"';

                return text;

            });

            csvData.push(rowData.join(","));

        });

        const csvContent = "\uFEFF" + csvData.join("\n");

        const blob = new Blob([csvContent], {
            type: "text/csv;charset=utf-8;"
        });

        const url = URL.createObjectURL(blob);

        const link = document.createElement("a");

        link.href = url;

        link.download = "global_petroleum_prices.csv";

        document.body.appendChild(link);

        link.click();

        document.body.removeChild(link);

        URL.revokeObjectURL(url);

    });

});


// =====================================================
// END OF PETROVISION JAVASCRIPT
// =====================================================
/* =========================================
   PHASE 37 - RESPONSIVE SIDEBAR
========================================= */

document.addEventListener("DOMContentLoaded", function () {

    const sidebar = document.getElementById("sidebar");
    const toggleButton = document.getElementById("sidebarToggle");
    const overlay = document.getElementById("sidebarOverlay");

    if (!sidebar || !toggleButton || !overlay) {
        return;
    }

    function openSidebar() {
        sidebar.classList.add("active");
        overlay.classList.add("active");
        toggleButton.setAttribute("aria-expanded", "true");
        toggleButton.innerHTML = "✕";
    }

    function closeSidebar() {
        sidebar.classList.remove("active");
        overlay.classList.remove("active");
        toggleButton.setAttribute("aria-expanded", "false");
        toggleButton.innerHTML = "☰";
    }

    toggleButton.addEventListener("click", function () {

        if (sidebar.classList.contains("active")) {
            closeSidebar();
        } else {
            openSidebar();
        }

    });

    overlay.addEventListener("click", closeSidebar);

    // Close sidebar after selecting a navigation link
    sidebar.querySelectorAll("a").forEach(function (link) {

        link.addEventListener("click", function () {
            if (window.innerWidth <= 768) {
                closeSidebar();
            }
        });

    });

    // Close sidebar when pressing Escape
    document.addEventListener("keydown", function (event) {

        if (event.key === "Escape") {
            closeSidebar();
        }

    });

    // Highlight current page
    const currentPath = window.location.pathname;

    sidebar.querySelectorAll("[data-page]").forEach(function (link) {

        const pagePath = link.getAttribute("data-page");

        if (pagePath === currentPath) {
            link.classList.add("active");
        } else {
            link.classList.remove("active");
        }

    });

    // Close sidebar when switching to desktop layout
    window.addEventListener("resize", function () {

        if (window.innerWidth > 768) {
            closeSidebar();
        }

    });

});