// Category Pie Chart
new Chart(document.getElementById("categoryChart"), {
    type: "pie",
    data: {
        labels: categoryLabels,
        datasets: [{ data: categoryValues }]
    }
});

// Monthly Spending Line Chart
new Chart(document.getElementById("monthlyChart"), {
    type: "line",
    data: {
        labels: monthLabels,
        datasets: [{
            label: "Monthly Spending",
            data: monthValues,
            borderWidth: 3
        }]
    }
});
