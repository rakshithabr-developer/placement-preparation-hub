document.addEventListener('DOMContentLoaded', function() {
    // chartLabels and chartData are defined in dashboard.html directly from Flask
    
    const ctx = document.getElementById('progressChart').getContext('2d');
    
    // Create a beautiful gradient for the line chart fill
    const gradient = ctx.createLinearGradient(0, 0, 0, 400);
    gradient.addColorStop(0, 'rgba(79, 70, 229, 0.5)'); // Indigo (matches --accent-primary)
    gradient.addColorStop(1, 'rgba(79, 70, 229, 0.0)');

    const config = {
        type: 'line',
        data: {
            labels: chartLabels,
            datasets: [{
                label: 'Activity Score',
                data: chartData,
                borderColor: '#4f46e5', // Indigo
                backgroundColor: gradient,
                borderWidth: 3,
                pointBackgroundColor: '#ffffff',
                pointBorderColor: '#4f46e5',
                pointBorderWidth: 2,
                pointRadius: 4,
                pointHoverRadius: 6,
                fill: true,
                tension: 0.4 // Smooth curves
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false // Hide legend for a cleaner look
                },
                tooltip: {
                    backgroundColor: 'rgba(15, 23, 42, 0.9)',
                    titleFont: {
                        family: 'Outfit',
                        size: 13
                    },
                    bodyFont: {
                        family: 'Outfit',
                        size: 14,
                        weight: 'bold'
                    },
                    padding: 12,
                    cornerRadius: 8,
                    displayColors: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    grid: {
                        color: '#f1f5f9',
                        drawBorder: false
                    },
                    ticks: {
                        font: {
                            family: 'Outfit',
                            size: 12
                        },
                        color: '#64748b'
                    }
                },
                x: {
                    grid: {
                        display: false,
                        drawBorder: false
                    },
                    ticks: {
                        font: {
                            family: 'Outfit',
                            size: 12
                        },
                        color: '#64748b'
                    }
                }
            },
            interaction: {
                intersect: false,
                mode: 'index',
            },
        }
    };

    // Initialize Chart.js
    const progressChart = new Chart(ctx, config);
    
    // Add simple animation to numbers in the metric cards
    const valueElements = document.querySelectorAll('.metric-value');
    
    valueElements.forEach(el => {
        // Extract numeric part and string part (like % or Days)
        const text = el.innerText;
        const match = text.match(/(\d+)(.*)/);
        
        if (match) {
            const target = parseInt(match[1]);
            const suffix = match[2];
            
            let current = 0;
            const increment = Math.max(1, Math.floor(target / 20));
            
            const timer = setInterval(() => {
                current += increment;
                if (current >= target) {
                    current = target;
                    clearInterval(timer);
                }
                el.innerText = current + suffix;
            }, 30);
        }
    });
});
