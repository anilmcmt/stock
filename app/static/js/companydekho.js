// CompanyDekho JavaScript

// Search stock function
async function searchStock() {
    const symbol = document.getElementById('stockSearch').value.trim().toUpperCase();

    if (!symbol) {
        alert('Please enter a stock symbol');
        return;
    }

    const resultsDiv = document.getElementById('analysisResults');
    resultsDiv.innerHTML = '<div style="text-align: center;"><div class="loading"></div><p>Analyzing stock data...</p></div>';

    try {
        // Fetch stock data - only for analysis, NO trading
        const response = await fetch(`/api/v1/stocks/${symbol}`);

        if (!response.ok) {
            throw new Error('Stock not found or API error');
        }

        const data = await response.json();
        displayStockAnalysis(data);

    } catch (error) {
        resultsDiv.innerHTML = `
            <div style="text-align: center; color: #ef4444;">
                <i class="fas fa-exclamation-circle" style="font-size: 3rem; margin-bottom: 20px;"></i>
                <h3>Error: ${error.message}</h3>
                <p>Please check the stock symbol and try again.</p>
            </div>
        `;
    }
}

// Display stock analysis (EDUCATIONAL ONLY - NO BUY/SELL)
function displayStockAnalysis(data) {
    const resultsDiv = document.getElementById('analysisResults');

    const changeClass = (data.day_change || 0) >= 0 ? 'positive' : 'negative';
    const changeIcon = (data.day_change || 0) >= 0 ? '▲' : '▼';

    resultsDiv.innerHTML = `
        <div class="stock-card">
            <div class="stock-header">
                <div class="stock-info">
                    <h3>${data.symbol} - ${data.company_name || 'N/A'}</h3>
                    <p style="color: #6b7280;">${data.sector || 'Sector N/A'} | ${data.exchange || 'NSE'}</p>
                </div>
                <div>
                    <div class="stock-price">₹${formatNumber(data.current_price || 0)}</div>
                    <div class="price-change ${changeClass}">
                        ${changeIcon} ₹${formatNumber(Math.abs(data.day_change || 0))} (${formatNumber(data.day_change_percent || 0)}%)
                    </div>
                </div>
            </div>

            <div class="metrics-grid">
                <div class="metric-box">
                    <div class="metric-label">Previous Close</div>
                    <div class="metric-value">₹${formatNumber(data.previous_close || 0)}</div>
                </div>
                <div class="metric-box">
                    <div class="metric-label">Volume</div>
                    <div class="metric-value">${formatVolume(data.volume || 0)}</div>
                </div>
                <div class="metric-box">
                    <div class="metric-label">Market Cap</div>
                    <div class="metric-value">₹${formatMarketCap(data.market_cap || 0)}</div>
                </div>
                <div class="metric-box">
                    <div class="metric-label">P/E Ratio</div>
                    <div class="metric-value">${data.pe_ratio ? formatNumber(data.pe_ratio) : 'N/A'}</div>
                </div>
            </div>

            <div style="margin-top: 30px; padding: 20px; background-color: #fef3c7; border-radius: 8px; border-left: 4px solid #f59e0b;">
                <h4 style="color: #f59e0b; margin-bottom: 10px;">
                    <i class="fas fa-info-circle"></i> Educational Information Only
                </h4>
                <p style="margin: 0;">
                    This analysis is for learning purposes only. We do NOT provide buy/sell recommendations.
                    Please consult a SEBI registered financial advisor before making any investment decisions.
                </p>
            </div>

            <div style="margin-top: 20px; padding: 20px; background-color: #fee2e2; border-radius: 8px; border-left: 4px solid #ef4444;">
                <h4 style="color: #ef4444; margin-bottom: 10px;">
                    <i class="fas fa-exclamation-triangle"></i> Important Disclaimer
                </h4>
                <ul style="margin: 0; padding-left: 20px;">
                    <li>CompanyDekho is NOT SEBI registered</li>
                    <li>This is for educational purposes only</li>
                    <li>NO investment advice is provided</li>
                    <li>NO buy/sell recommendations are made</li>
                    <li>Always do your own research</li>
                </ul>
            </div>

            <div style="margin-top: 20px; padding: 20px; background-color: #f3f4f6; border-radius: 8px;">
                <h4 style="margin-bottom: 15px;"><i class="fas fa-chart-area"></i> Price Range Analysis (Educational)</h4>
                <div class="metrics-grid">
                    <div class="metric-box">
                        <div class="metric-label">52 Week High</div>
                        <div class="metric-value">${data.week_52_high ? '₹' + formatNumber(data.week_52_high) : 'N/A'}</div>
                    </div>
                    <div class="metric-box">
                        <div class="metric-label">52 Week Low</div>
                        <div class="metric-value">${data.week_52_low ? '₹' + formatNumber(data.week_52_low) : 'N/A'}</div>
                    </div>
                    <div class="metric-box">
                        <div class="metric-label">Today's High</div>
                        <div class="metric-value">${data.day_high ? '₹' + formatNumber(data.day_high) : 'N/A'}</div>
                    </div>
                    <div class="metric-box">
                        <div class="metric-label">Today's Low</div>
                        <div class="metric-value">${data.day_low ? '₹' + formatNumber(data.day_low) : 'N/A'}</div>
                    </div>
                </div>
                <p style="margin-top: 15px; color: #6b7280; font-size: 0.9rem;">
                    <strong>Note:</strong> Price ranges help understand volatility and historical performance patterns for educational learning.
                </p>
            </div>
        </div>
    `;
}

// Helper functions
function formatNumber(num) {
    if (!num || num === 0) return '0.00';
    return parseFloat(num).toLocaleString('en-IN', {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    });
}

function formatVolume(vol) {
    if (!vol || vol === 0) return 'N/A';
    if (vol >= 10000000) return (vol / 10000000).toFixed(2) + ' Cr';
    if (vol >= 100000) return (vol / 100000).toFixed(2) + ' L';
    if (vol >= 1000) return (vol / 1000).toFixed(2) + ' K';
    return vol.toLocaleString('en-IN');
}

function formatMarketCap(cap) {
    if (!cap || cap === 0) return 'N/A';
    if (cap >= 1000000000000) return (cap / 1000000000000).toFixed(2) + ' T';
    if (cap >= 10000000000) return (cap / 10000000000).toFixed(2) + ' K Cr';
    if (cap >= 10000000) return (cap / 10000000).toFixed(2) + ' Cr';
    return (cap / 100000).toFixed(2) + ' L';
}

// Enter key support
document.getElementById('stockSearch')?.addEventListener('keypress', function(e) {
    if (e.key === 'Enter') {
        searchStock();
    }
});

// Smooth scrolling
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

// Show disclaimer on page load
window.addEventListener('load', function() {
    console.log('%c⚠️ DISCLAIMER ⚠️', 'font-size: 20px; color: red; font-weight: bold;');
    console.log('%cCompanyDekho is NOT SEBI registered.', 'font-size: 14px; color: orange;');
    console.log('%cThis platform is for educational purposes ONLY.', 'font-size: 14px; color: orange;');
    console.log('%cWe do NOT provide investment advice or buy/sell recommendations.', 'font-size: 14px; color: orange;');
    console.log('%cPlease consult a registered financial advisor before investing.', 'font-size: 14px; color: orange;');
});
