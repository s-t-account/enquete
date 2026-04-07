// dashboard.js

document.addEventListener("DOMContentLoaded", function () {

    document.querySelectorAll("canvas[id^='chart_']").forEach(canvas => {
        const id = canvas.id.replace("chart_", "");

        const labels = window["chartLabels_" + id] || [];
        const data = window["chartData_" + id] || [];

        const type = canvas.dataset.type || "pie";

        // 共通オプション
        const options = {
            plugins: {
                legend: { display: false }
            },
            maintainAspectRatio: false,   // ★ カードのサイズにフィットさせる
        };

        // ★ グラフタイプごとにサイズ調整
        if (type === "pie") {
            options.layout = {
                padding: 20
            };
        }

        if (type === "bar") {
            options.scales = {
                y: {
                    beginAtZero: true,
                    ticks: { stepSize: 1 }
                }
            };
            options.layout = {
                padding: 10
            };
        }

        new Chart(canvas, {
            type: type,
            data: {
                labels: labels,
                datasets: [{
                    data: data,
                    backgroundColor: [
                        "#4e79a7", "#f28e2b", "#e15759",
                        "#76b7b2", "#59a14f", "#edc948"
                    ],
                }]
            },
            options: options
        });
    });

});
