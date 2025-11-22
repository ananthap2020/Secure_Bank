document.addEventListener('DOMContentLoaded', function() {
    // Get form elements
    const savingsForm = document.getElementById('savingsForm');
    const yearsToGrow = document.getElementById('yearsToGrow');
    const yearsToGrowSlider = document.getElementById('yearsToGrowSlider');
    const interestRate = document.getElementById('interestRate');
    const interestRateSlider = document.getElementById('interestRateSlider');
    const resultsDiv = document.getElementById('results');
    const noResultsDiv = document.getElementById('noResults');
    const goalAmount = document.getElementById('goalAmount');
    const requiredSavings = document.getElementById('requiredSavings');
    const progressBar = document.getElementById('progressBar');
    const progressLabel = document.getElementById('progressLabel');
    const progressValue = document.getElementById('progressValue');
    const saveGoalBtn = document.getElementById('saveGoalBtn');
    const printResultsBtn = document.getElementById('printResultsBtn');
    
    // Sync sliders with input fields
    if (yearsToGrowSlider && yearsToGrow) {
        yearsToGrowSlider.addEventListener('input', function() {
            yearsToGrow.value = this.value;
        });
        
        yearsToGrow.addEventListener('input', function() {
            yearsToGrowSlider.value = this.value;
        });
    }
    
    if (interestRateSlider && interestRate) {
        interestRateSlider.addEventListener('input', function() {
            interestRate.value = this.value;
        });
        
        interestRate.addEventListener('input', function() {
            interestRateSlider.value = this.value;
        });
    }
    
    // Handle form submission
    if (savingsForm) {
        savingsForm.addEventListener('submit', function(e) {
            e.preventDefault();
            calculateSavings();
        });
    }
    
    // Calculate savings based on form inputs
    function calculateSavings() {
        // Get form values
        const goalType = document.querySelector('input[name="goalType"]:checked').value;
        const savingsGoalName = document.getElementById('savingsGoal').value || 'Your Goal';
        const years = parseFloat(yearsToGrow.value) || 5;
        const targetAmt = parseFloat(document.getElementById('targetAmount').value) || 10000;
        const initialAmt = parseFloat(document.getElementById('initialInvestment').value) || 0;
        const monthlyAmt = parseFloat(document.getElementById('monthlyContribution').value) || 100;
        const rate = parseFloat(interestRate.value) || 3.0;
        const compoundFreq = parseInt(document.getElementById('compoundFrequency').value) || 12;
        const savingsFreq = document.getElementById('savingsFrequency').value;
        
        // Convert savings frequency to number of deposits per year
        let depositsPerYear = 12; // Default to monthly
        switch(savingsFreq) {
            case 'weekly': depositsPerYear = 52; break;
            case 'fortnightly': depositsPerYear = 26; break;
            case 'monthly': depositsPerYear = 12; break;
            case 'quarterly': depositsPerYear = 4; break;
            case 'annually': depositsPerYear = 1; break;
        }
        
        // Calculate future value
        const r = rate / 100 / compoundFreq; // Interest rate per period
        const n = compoundFreq * years; // Total number of compounding periods
        const t = years * depositsPerYear; // Total number of deposits
        
        // Calculate future value of initial investment
        const initialFV = initialAmt * Math.pow(1 + r, n);
        
        // Calculate future value of regular deposits
        // PMT * (((1 + r)^n - 1) / r)
        const depositAmount = monthlyAmt * (12 / depositsPerYear); // Normalize to annual amount
        const regularFV = (depositAmount / depositsPerYear) * ((Math.pow(1 + r, n) - 1) / r) * (1 + r);
        
        // Total future value
        const totalFV = initialFV + regularFV;
        
        // Update UI with results
        goalAmount.textContent = formatCurrency(targetAmt);
        requiredSavings.textContent = formatCurrency(depositAmount);
        
        // Update progress bar
        const progressPct = Math.min(100, Math.round((initialAmt / targetAmt) * 100));
        progressBar.style.width = progressPct + '%';
        progressLabel.textContent = progressPct + '% Complete';
        progressValue.textContent = formatCurrency(initialAmt) + ' / ' + formatCurrency(targetAmt);
        
        // Show results
        noResultsDiv.classList.add('hidden');
        resultsDiv.classList.remove('hidden');
        resultsDiv.classList.add('animate-fade-in');
        
        // Create chart
        createChart(years, initialAmt, targetAmt, totalFV);
        
        // Add animation to progress bar
        setTimeout(() => {
            progressBar.classList.add('progress-animate');
        }, 100);
    }
    
    // Format currency
    function formatCurrency(value) {
        return '$' + value.toLocaleString('en-US', {
            minimumFractionDigits: 2,
            maximumFractionDigits: 2
        });
    }
    
    // Create chart
    function createChart(years, initialAmount, targetAmount, projectedAmount) {
        const ctx = document.getElementById('savingsChart').getContext('2d');
        
        // Destroy existing chart if it exists
        if (window.savingsChart instanceof Chart) {
            window.savingsChart.destroy();
        }
        
        // Generate labels for each year
        const labels = Array.from({length: years + 1}, (_, i) => i);
        
        // Generate data points for the growth curve
        const growthData = labels.map(year => {
            const progress = year / years;
            // Simple compound growth approximation
            return initialAmount + (projectedAmount - initialAmount) * Math.pow(progress, 1);
        });
        
        // Create target line data
        const targetData = labels.map(() => targetAmount);
        
        // Create the chart
        window.savingsChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [
                    {
                        label: 'Projected Savings',
                        data: growthData,
                        borderColor: 'rgba(16, 185, 129, 1)',
                        backgroundColor: 'rgba(16, 185, 129, 0.1)',
                        fill: true,
                        tension: 0.4
                    },
                    {
                        label: 'Target Amount',
                        data: targetData,
                        borderColor: 'rgba(239, 68, 68, 1)',
                        borderDash: [5, 5],
                        fill: false,
                        pointRadius: 0
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    tooltip: {
                        mode: 'index',
                        intersect: false,
                        callbacks: {
                            label: function(context) {
                                let label = context.dataset.label || '';
                                if (label) {
                                    label += ': ';
                                }
                                label += formatCurrency(context.parsed.y);
                                return label;
                            }
                        }
                    },
                    legend: {
                        position: 'top',
                        labels: {
                            usePointStyle: true,
                            boxWidth: 6
                        }
                    }
                },
                scales: {
                    x: {
                        title: {
                            display: true,
                            text: 'Years'
                        }
                    },
                    y: {
                        title: {
                            display: true,
                            text: 'Amount ($)'
                        },
                        ticks: {
                            callback: function(value) {
                                return '$' + value.toLocaleString();
                            }
                        }
                    }
                },
                animation: {
                    duration: 1500,
                    easing: 'easeOutQuart'
                }
            }
        });
    }
    
    // Handle save goal button
    if (saveGoalBtn) {
        saveGoalBtn.addEventListener('click', function() {
            // Show success message with animation
            const successMessage = document.createElement('div');
            successMessage.className = 'fixed top-4 right-4 bg-green-500 text-white px-4 py-2 rounded-lg shadow-lg animate-slide-up z-50';
            successMessage.textContent = 'Goal saved successfully!';
            document.body.appendChild(successMessage);
            
            // Remove message after 3 seconds
            setTimeout(() => {
                successMessage.classList.add('animate-fade-out');
                setTimeout(() => {
                    document.body.removeChild(successMessage);
                }, 500);
            }, 3000);
        });
    }
    
    // Handle print results button
    if (printResultsBtn) {
        printResultsBtn.addEventListener('click', function() {
            window.print();
        });
    }
    
    // Add input animations
    const inputs = document.querySelectorAll('input, select');
    inputs.forEach(input => {
        input.addEventListener('focus', function() {
            this.closest('.space-y-2').classList.add('scale-105');
            this.classList.add('ring-2', 'ring-red-500');
        });
        
        input.addEventListener('blur', function() {
            this.closest('.space-y-2').classList.remove('scale-105');
            this.classList.remove('ring-2', 'ring-red-500');
        });
    });
});