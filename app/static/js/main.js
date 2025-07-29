// Indian Stocks Expert - Main JavaScript

// Global configuration
const API_BASE_URL = '/api/v1';
const REFRESH_INTERVAL = 60000; // 1 minute

// Initialize on document ready
$(document).ready(function() {
    // Initialize tooltips
    $('[data-bs-toggle="tooltip"]').tooltip();
    
    // Initialize popovers
    $('[data-bs-toggle="popover"]').popover();
    
    // Set up global AJAX error handling
    $.ajaxSetup({
        error: function(xhr, status, error) {
            console.error('AJAX Error:', status, error);
            if (xhr.status === 401) {
                showNotification('Session expired. Please login again.', 'error');
                setTimeout(() => {
                    window.location.href = '/login';
                }, 2000);
            } else if (xhr.status === 429) {
                showNotification('Rate limit exceeded. Please try again later.', 'warning');
            } else if (xhr.status === 500) {
                showNotification('Server error. Please try again later.', 'error');
            }
        }
    });
    
    // Initialize WebSocket for real-time updates
    // Temporarily disabled to avoid connection errors
    // initializeWebSocket();
    
    // Set up auto-refresh for market data
    if (window.location.pathname === '/dashboard') {
        setInterval(refreshMarketData, REFRESH_INTERVAL);
    }
    
    // Initialize theme
    initializeTheme();
});

// WebSocket connection for real-time updates
let ws = null;
function initializeWebSocket() {
    try {
        const wsUrl = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        ws = new WebSocket(`${wsUrl}//${window.location.host}/ws`);
        
        ws.onopen = function() {
            console.log('WebSocket connected');
        };
        
        ws.onmessage = function(event) {
            const data = JSON.parse(event.data);
            handleRealtimeUpdate(data);
        };
        
        ws.onerror = function(error) {
            console.error('WebSocket error:', error);
        };
        
        ws.onclose = function() {
            console.log('WebSocket disconnected. Reconnecting in 5 seconds...');
            setTimeout(initializeWebSocket, 5000);
        };
    } catch (error) {
        console.error('Failed to initialize WebSocket:', error);
    }
}

// Handle real-time updates
function handleRealtimeUpdate(data) {
    switch(data.type) {
        case 'price_update':
            updateStockPrice(data.symbol, data.price, data.change);
            break;
        case 'market_status':
            updateMarketStatus(data.status);
            break;
        case 'alert':
            showPriceAlert(data);
            break;
        case 'news':
            showNewsAlert(data);
            break;
    }
}

// Update stock price in UI
function updateStockPrice(symbol, price, change) {
    const priceElements = $(`.stock-price[data-symbol="${symbol}"]`);
    priceElements.each(function() {
        const oldPrice = parseFloat($(this).text().replace('₹', ''));
        $(this).text(`₹${price.toFixed(2)}`);
        
        // Animate price change
        if (price > oldPrice) {
            $(this).addClass('price-up').removeClass('price-down');
            // $(this).parent().effect('highlight', {color: '#d4edda'}, 1000);
        } else if (price < oldPrice) {
            $(this).addClass('price-down').removeClass('price-up');
            // $(this).parent().effect('highlight', {color: '#f8d7da'}, 1000);
        }
    });
    
    // Update change percentage
    const changeElements = $(`.stock-change[data-symbol="${symbol}"]`);
    changeElements.text(`${change > 0 ? '+' : ''}${change.toFixed(2)}%`);
    changeElements.removeClass('text-success text-danger').addClass(change > 0 ? 'text-success' : 'text-danger');
}

// Update market status
function updateMarketStatus(status) {
    const statusElement = $('#marketStatus');
    statusElement.text(status);
    statusElement.removeClass('market-status open closed').addClass(`market-status ${status.toLowerCase()}`);
}

// Show price alert
function showPriceAlert(alert) {
    const alertHtml = `
        <div class="alert alert-${alert.type} alert-dismissible fade show price-alert" role="alert">
            <strong>${alert.symbol}</strong> ${alert.message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;
    $('body').append(alertHtml);
    
    // Auto-dismiss after 10 seconds
    setTimeout(() => {
        $('.price-alert').fadeOut(function() {
            $(this).remove();
        });
    }, 10000);
}

// Show news alert
function showNewsAlert(news) {
    if (Notification.permission === 'granted') {
        new Notification('Market News', {
            body: news.title,
            icon: '/static/images/icon.png',
            tag: news.id
        });
    }
}

// Refresh market data
function refreshMarketData() {
    $.get(`${API_BASE_URL}/stocks/overview`, function(data) {
        // Update indices
        if (data.indices) {
            Object.entries(data.indices).forEach(([index, value]) => {
                $(`#${index.toLowerCase()}-value`).text(`₹${value.value.toFixed(2)}`);
                $(`#${index.toLowerCase()}-change`).text(`${value.change > 0 ? '+' : ''}${value.change.toFixed(2)}%`);
            });
        }
        
        // Update top gainers/losers
        updateTopMovers(data.top_gainers, data.top_losers);
    });
}

// Update top movers
function updateTopMovers(gainers, losers) {
    // Update gainers
    const gainersHtml = gainers.map(stock => `
        <tr>
            <td><a href="/stocks?symbol=${stock.symbol}">${stock.symbol}</a></td>
            <td>₹${stock.price.toFixed(2)}</td>
            <td class="text-success">+${stock.change.toFixed(2)}%</td>
        </tr>
    `).join('');
    $('#topGainersTable tbody').html(gainersHtml);
    
    // Update losers
    const losersHtml = losers.map(stock => `
        <tr>
            <td><a href="/stocks?symbol=${stock.symbol}">${stock.symbol}</a></td>
            <td>₹${stock.price.toFixed(2)}</td>
            <td class="text-danger">${stock.change.toFixed(2)}%</td>
        </tr>
    `).join('');
    $('#topLosersTable tbody').html(losersHtml);
}

// Show notification
function showNotification(message, type = 'info') {
    const toastHtml = `
        <div class="toast" role="alert" aria-live="assertive" aria-atomic="true">
            <div class="toast-header bg-${type} text-white">
                <strong class="me-auto">Notification</strong>
                <button type="button" class="btn-close btn-close-white" data-bs-dismiss="toast"></button>
            </div>
            <div class="toast-body">
                ${message}
            </div>
        </div>
    `;
    
    const toastContainer = $('#toastContainer');
    if (toastContainer.length === 0) {
        $('body').append('<div id="toastContainer" class="toast-container position-fixed bottom-0 end-0 p-3"></div>');
    }
    
    const toastElement = $(toastHtml);
    $('#toastContainer').append(toastElement);
    
    const toast = new bootstrap.Toast(toastElement[0]);
    toast.show();
    
    // Remove after hidden
    toastElement.on('hidden.bs.toast', function() {
        $(this).remove();
    });
}

// Format number as Indian currency
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'INR',
        minimumFractionDigits: 2
    }).format(amount);
}

// Format large numbers
function formatNumber(num) {
    if (num >= 10000000) {
        return (num / 10000000).toFixed(2) + ' Cr';
    } else if (num >= 100000) {
        return (num / 100000).toFixed(2) + ' L';
    } else if (num >= 1000) {
        return (num / 1000).toFixed(2) + ' K';
    }
    return num.toString();
}

// Debounce function
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Stock search autocomplete
function initializeStockSearch(inputSelector) {
    // Commented out autocomplete until jQuery UI autocomplete is added
    console.log('Stock search initialized for:', inputSelector);
    // $(inputSelector).autocomplete({
    //     source: function(request, response) {
    //         $.ajax({
    //             url: `${API_BASE_URL}/stocks/search`,
    //             data: { q: request.term },
    //             success: function(data) {
    //                 response(data.results.map(item => ({
    //                     label: `${item.symbol} - ${item.name}`,
    //                     value: item.symbol,
    //                     data: item
    //                 })));
    //             }
    //         });
    //     },
    //     minLength: 2,
    //     select: function(event, ui) {
    //         $(this).val(ui.item.value);
    //         if (typeof onStockSelected === 'function') {
    //             onStockSelected(ui.item.data);
    //         }
    //     }
    // });
}

// Export data to CSV
function exportToCSV(data, filename) {
    const csv = convertToCSV(data);
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    const url = URL.createObjectURL(blob);
    
    link.setAttribute('href', url);
    link.setAttribute('download', filename);
    link.style.visibility = 'hidden';
    
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}

// Convert data to CSV format
function convertToCSV(data) {
    if (!data || data.length === 0) return '';
    
    const headers = Object.keys(data[0]);
    const csvHeaders = headers.join(',');
    
    const csvRows = data.map(row => {
        return headers.map(header => {
            const value = row[header];
            return typeof value === 'string' && value.includes(',') ? `"${value}"` : value;
        }).join(',');
    });
    
    return [csvHeaders, ...csvRows].join('\n');
}

// Theme management
function initializeTheme() {
    const savedTheme = localStorage.getItem('theme') || 'light';
    setTheme(savedTheme);
}

function setTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    localStorage.setItem('theme', theme);
    
    // Update theme toggle button
    const themeToggle = $('#themeToggle');
    if (theme === 'dark') {
        themeToggle.html('<i class="fas fa-sun"></i>');
    } else {
        themeToggle.html('<i class="fas fa-moon"></i>');
    }
}

function toggleTheme() {
    const currentTheme = document.documentElement.getAttribute('data-theme');
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
    setTheme(newTheme);
}

// Loading state management
function showLoading(element) {
    const loadingHtml = `
        <div class="text-center p-4">
            <div class="spinner-border text-primary" role="status">
                <span class="visually-hidden">Loading...</span>
            </div>
        </div>
    `;
    $(element).html(loadingHtml);
}

function hideLoading(element) {
    $(element).find('.spinner-border').parent().remove();
}

// Form validation
function validateForm(formSelector) {
    const form = $(formSelector);
    const inputs = form.find('input[required], select[required], textarea[required]');
    let isValid = true;
    
    inputs.each(function() {
        if (!$(this).val()) {
            $(this).addClass('is-invalid');
            isValid = false;
        } else {
            $(this).removeClass('is-invalid');
        }
    });
    
    return isValid;
}

// Copy to clipboard
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(function() {
        showNotification('Copied to clipboard!', 'success');
    }, function(err) {
        console.error('Could not copy text: ', err);
    });
}

// Request notification permission
function requestNotificationPermission() {
    if ('Notification' in window && Notification.permission === 'default') {
        Notification.requestPermission();
    }
}

// Keyboard shortcuts
$(document).keydown(function(e) {
    // Ctrl+K or Cmd+K for search
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
        e.preventDefault();
        $('#globalSearch').focus();
    }
    
    // Escape to close modals
    if (e.key === 'Escape') {
        $('.modal.show').modal('hide');
    }
});

// Global search
$('#globalSearch').on('input', debounce(function() {
    const query = $(this).val();
    if (query.length < 2) return;
    
    $.get(`${API_BASE_URL}/search`, { q: query }, function(results) {
        displaySearchResults(results);
    });
}, 300));

// Utility functions
const Utils = {
    formatCurrency,
    formatNumber,
    debounce,
    showNotification,
    showLoading,
    hideLoading,
    validateForm,
    copyToClipboard,
    exportToCSV
};

// Export for use in other scripts
window.StockApp = {
    Utils,
    API_BASE_URL,
    ws,
    initializeStockSearch,
    requestNotificationPermission,
    toggleTheme
};