// AeroRiskAI - Production Engine & Interactive Visuals

let trendChartInstance = null;
let caseStudyChartInstance = null;

const CITY_METADATA = {
    'Delhi': { title: 'Delhi (NCR)', state: 'NCR', station: 'Anand Vihar', risk: 'Severe', badgeClass: 'badge-danger', aqi: '319.2', aqiColor: 'text-red', time: 'Telemetry updated 10m ago', desc: 'Heavy stubble burning crop residue impact in North India, high baseline particulate density (PM₂.₅: 145 µg/m³), and winter atmospheric inversion lock.', pm25: 145, pm10: 260, no2: 48, so2: 16, co: 1.5, temp: 24, humidity: 65, wind: 9, stubble: true, diwali: false },
    'Lucknow': { title: 'Lucknow (UP)', state: 'Uttar Pradesh', station: 'Talkatora', risk: 'Severe', badgeClass: 'badge-danger', aqi: '298.5', aqiColor: 'text-red', time: 'Telemetry updated 15m ago', desc: 'Central Indo-Gangetic basin particulate entrapment, agricultural residue smoke inflow, and low wind dispersion.', pm25: 138, pm10: 245, no2: 44, so2: 15, co: 1.4, temp: 22, humidity: 68, wind: 7, stubble: true, diwali: false },
    'Kanpur': { title: 'Kanpur (UP)', state: 'Uttar Pradesh', station: 'Nehru Nagar', risk: 'Poor', badgeClass: 'badge-warning', aqi: '285.0', aqiColor: 'text-orange', time: 'Telemetry updated 12m ago', desc: 'Industrial tannery and combustion emissions mixed with Gangetic plain atmospheric inversion.', pm25: 130, pm10: 235, no2: 46, so2: 20, co: 1.5, temp: 23, humidity: 64, wind: 8, stubble: true, diwali: false },
    'Mumbai': { title: 'Mumbai (MH)', state: 'Maharashtra', station: 'Bandra Kurla', risk: 'Moderate', badgeClass: 'badge-amber', aqi: '162.4', aqiColor: 'text-amber', time: 'Telemetry updated 8m ago', desc: 'Coastal sea breeze dispersion provides periodic atmospheric cleansing, offset by heavy vehicular urban corridors.', pm25: 58, pm10: 112, no2: 42, so2: 14, co: 1.1, temp: 29, humidity: 76, wind: 15, stubble: false, diwali: false },
    'Jaipur': { title: 'Jaipur (RJ)', state: 'Rajasthan', station: 'Adarsh Nagar', risk: 'Poor', badgeClass: 'badge-warning', aqi: '225.8', aqiColor: 'text-orange', time: 'Telemetry updated 20m ago', desc: 'Thar desert mineral dust contribution combined with seasonal regional biomass burning in neighboring agricultural belts.', pm25: 85, pm10: 175, no2: 38, so2: 13, co: 1.2, temp: 28, humidity: 45, wind: 10, stubble: true, diwali: false },
    'Ahmedabad': { title: 'Ahmedabad (GJ)', state: 'Gujarat', station: 'Maninagar', risk: 'Moderate', badgeClass: 'badge-amber', aqi: '188.0', aqiColor: 'text-amber', time: 'Telemetry updated 25m ago', desc: 'Semi-arid industrial emissions mixed with dry mineral dust and commercial transport corridor exhausts.', pm25: 74, pm10: 152, no2: 40, so2: 16, co: 1.2, temp: 31, humidity: 50, wind: 11, stubble: false, diwali: false },
    'Chennai': { title: 'Chennai (TN)', state: 'Tamil Nadu', station: 'Velachery', risk: 'Satisfactory', badgeClass: 'badge-success', aqi: '82.1', aqiColor: 'text-emerald', time: 'Telemetry updated 5m ago', desc: 'Equatorial coastal climate with continuous maritime ventilation and low seasonal biomass burning vulnerability.', pm25: 42, pm10: 78, no2: 28, so2: 10, co: 0.8, temp: 30, humidity: 80, wind: 16, stubble: false, diwali: false },
    'Bengaluru': { title: 'Bengaluru (KA)', state: 'Karnataka', station: 'BTM Layout', risk: 'Satisfactory', badgeClass: 'badge-success', aqi: '68.5', aqiColor: 'text-emerald', time: 'Telemetry updated 14m ago', desc: 'Deccan plateau elevation and favorable micro-climate maintain optimal particulate dispersion throughout most seasons.', pm25: 38, pm10: 72, no2: 26, so2: 8, co: 0.7, temp: 25, humidity: 62, wind: 14, stubble: false, diwali: false },
    'Hyderabad': { title: 'Hyderabad (TS)', state: 'Telangana', station: 'Sanathnagar', risk: 'Moderate', badgeClass: 'badge-amber', aqi: '124.0', aqiColor: 'text-amber', time: 'Telemetry updated 18m ago', desc: 'Plateau topography with localized industrial zone emissions and moderate vehicle traffic density.', pm25: 48, pm10: 92, no2: 34, so2: 11, co: 0.9, temp: 27, humidity: 58, wind: 12, stubble: false, diwali: false },
    'Kolkata': { title: 'Kolkata (WB)', state: 'West Bengal', station: 'Jadavpur', risk: 'Moderate', badgeClass: 'badge-amber', aqi: '195.2', aqiColor: 'text-amber', time: 'Telemetry updated 30m ago', desc: 'Gangetic delta humidity and winter thermal stagnation cause evening smog entrapment across suburban zones.', pm25: 88, pm10: 165, no2: 44, so2: 14, co: 1.3, temp: 26, humidity: 74, wind: 9, stubble: false, diwali: false },
    'Patna': { title: 'Patna (BH)', state: 'Bihar', station: 'DRM Office', risk: 'Severe', badgeClass: 'badge-danger', aqi: '328.0', aqiColor: 'text-red', time: 'Telemetry updated 11m ago', desc: 'Deep Gangetic basin geography traps crop residue smoke and fine particulate emissions throughout late autumn and winter.', pm25: 148, pm10: 275, no2: 50, so2: 18, co: 1.8, temp: 21, humidity: 72, wind: 6, stubble: true, diwali: false }
};

document.addEventListener('DOMContentLoaded', () => {
    initAtmosphereCanvas();
    initCounterAnimation();
    initCaseStudyChart();
    initRegionalCitySelector();
    initPredictionForm();
    initTrendChart();
    setupCityFilterButtons();
});

// 1. Atmosphere Particle Mesh Animation
function initAtmosphereCanvas() {
    const canvas = document.getElementById('atmosphere-canvas');
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    let width = (canvas.width = canvas.parentElement.clientWidth);
    let height = (canvas.height = canvas.parentElement.clientHeight);

    window.addEventListener('resize', () => {
        if (!canvas) return;
        width = canvas.width = canvas.parentElement.clientWidth;
        height = canvas.height = canvas.parentElement.clientHeight;
    });

    const particles = Array.from({ length: 35 }, () => ({
        x: Math.random() * width,
        y: Math.random() * height,
        radius: Math.random() * 2 + 1,
        vx: Math.random() * 0.4 - 0.2,
        vy: Math.random() * -0.3 - 0.1,
        alpha: Math.random() * 0.4 + 0.1
    }));

    function animate() {
        ctx.clearRect(0, 0, width, height);
        particles.forEach(p => {
            p.x += p.vx;
            p.y += p.vy;
            if (p.x < 0) p.x = width;
            if (p.x > width) p.x = 0;
            if (p.y < 0) p.y = height;
            ctx.beginPath();
            ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
            ctx.fillStyle = `rgba(34, 211, 238, ${p.alpha})`;
            ctx.fill();
        });
        requestAnimationFrame(animate);
    }
    animate();
}

// 2. Stat Count-Up Observer
function initCounterAnimation() {
    const counters = document.querySelectorAll('.counter');
    if (!counters.length) return;

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const el = entry.target;
                const targetVal = parseFloat(el.dataset.target);
                const decimals = parseInt(el.dataset.decimals || 0);
                const duration = 1200;
                const startTime = performance.now();

                function updateCount(currentTime) {
                    const elapsed = currentTime - startTime;
                    const progress = Math.min(elapsed / duration, 1);
                    const easeProgress = 1 - Math.pow(1 - progress, 3);
                    const currentVal = targetVal * easeProgress;
                    el.innerText = currentVal.toFixed(decimals);
                    if (progress < 1) {
                        requestAnimationFrame(updateCount);
                    } else {
                        el.innerText = targetVal.toFixed(decimals);
                    }
                }
                requestAnimationFrame(updateCount);
                observer.unobserve(el);
            }
        });
    }, { threshold: 0.5 });

    counters.forEach(c => observer.observe(c));
}

// 3. Case Study Chart (Full Width)
function initCaseStudyChart() {
    const ctx = document.getElementById('caseStudyChart');
    if (!ctx) return;

    caseStudyChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: ['Nov 10', 'Nov 11', 'Nov 12', 'Nov 13 (Peak)', 'Nov 14', 'Nov 15', 'Nov 16'],
            datasets: [
                {
                    label: 'Model Forecast Risk Score (%)',
                    data: [42, 58, 88, 94, 82, 65, 45],
                    borderColor: '#22d3ee',
                    backgroundColor: 'rgba(34, 211, 238, 0.1)',
                    borderWidth: 2.5,
                    fill: true,
                    tension: 0.3,
                    yAxisID: 'yRisk'
                },
                {
                    label: 'Actual Recorded AQI',
                    data: [195, 230, 310, 342, 305, 260, 210],
                    borderColor: '#ef4444',
                    borderWidth: 2,
                    borderDash: [4, 4],
                    pointRadius: 4,
                    fill: false,
                    yAxisID: 'yAQI'
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    labels: { color: 'rgba(249, 250, 251, 0.8)', font: { family: 'Inter', size: 12, weight: 500 } }
                }
            },
            scales: {
                x: { grid: { color: 'rgba(255, 255, 255, 0.04)' }, ticks: { color: 'rgba(249, 250, 251, 0.6)' } },
                yRisk: {
                    position: 'left', min: 0, max: 100,
                    grid: { color: 'rgba(255, 255, 255, 0.04)' },
                    ticks: { color: '#22d3ee', callback: v => v + '%' }
                },
                yAQI: {
                    position: 'right', min: 100, max: 400,
                    grid: { drawOnChartArea: false },
                    ticks: { color: '#ef4444' }
                }
            }
        }
    });
}

// 4. Regional City Selector & Dynamic Detail Panel
function initRegionalCitySelector() {
    const cards = document.querySelectorAll('.city-selector-card');
    const citySelect = document.getElementById('input-city');
    const filterItems = document.querySelectorAll('.summary-filter-item');

    const detailAqiNum = document.getElementById('detail-aqi-num');
    const detailCityName = document.getElementById('detail-city-name');
    const detailBadge = document.getElementById('detail-risk-badge');
    const detailTimestamp = document.getElementById('detail-timestamp');
    const detailDesc = document.getElementById('detail-city-desc');

    function selectCity(cityName) {
        const meta = CITY_METADATA[cityName];
        if (!meta) return;

        // Active Card Highlight
        cards.forEach(c => {
            c.classList.toggle('active', c.dataset.city === cityName);
        });

        // Sync Dropdown
        if (citySelect) citySelect.value = cityName;

        // Sync Historical Chart Filter Buttons
        const chartBtns = document.querySelectorAll('.city-filter-btn');
        chartBtns.forEach(b => b.classList.toggle('active', b.dataset.city === cityName));

        // Auto-fill Input Form
        const pm25 = document.getElementById('input-pm25');
        const pm10 = document.getElementById('input-pm10');
        const no2 = document.getElementById('input-no2');
        const so2 = document.getElementById('input-so2');
        const co = document.getElementById('input-co');
        const temp = document.getElementById('input-temp');
        const humidity = document.getElementById('input-humidity');
        const wind = document.getElementById('input-wind');
        const stubble = document.getElementById('check-stubble');

        if (pm25) pm25.value = meta.pm25;
        if (pm10) pm10.value = meta.pm10;
        if (no2) no2.value = meta.no2;
        if (so2) so2.value = meta.so2;
        if (co) co.value = meta.co;
        if (temp) temp.value = meta.temp;
        if (humidity) humidity.value = meta.humidity;
        if (wind) wind.value = meta.wind;
        if (stubble) stubble.checked = meta.stubble;

        // Update Dynamic Detail Panel
        if (detailAqiNum) {
            detailAqiNum.innerText = meta.aqi;
            detailAqiNum.className = `fs-2xl font-extrabold ${meta.aqiColor}`;
        }
        if (detailCityName) detailCityName.innerText = meta.title;
        if (detailBadge) {
            detailBadge.innerText = `${meta.risk} Risk`;
            detailBadge.className = `badge ${meta.badgeClass}`;
        }
        if (detailTimestamp) detailTimestamp.innerHTML = `<i data-lucide="clock" class="icon-xs me-1"></i> ${meta.time}`;
        if (detailDesc) detailDesc.innerText = meta.desc;

        if (window.lucide) lucide.createIcons();

        // Refresh Prediction & Trend Chart
        const form = document.getElementById('prediction-form');
        if (form) form.dispatchEvent(new Event('submit'));
        initTrendChart(cityName);
    }

    cards.forEach(card => {
        card.addEventListener('click', () => selectCity(card.dataset.city));
    });

    if (citySelect) {
        citySelect.addEventListener('change', (e) => selectCity(e.target.value));
    }

    // National Summary Filter Click Handler
    filterItems.forEach(item => {
        item.addEventListener('click', () => {
            filterItems.forEach(f => f.classList.remove('active'));
            item.classList.add('active');

            const filter = item.dataset.filter;
            cards.forEach(c => {
                if (filter === 'all' || c.dataset.risk === filter) {
                    c.classList.remove('dimmed');
                } else {
                    c.classList.add('dimmed');
                }
            });
        });
    });
}

// 5. Prediction Form with Skeleton Loader & Latency Timer
function initPredictionForm() {
    const form = document.getElementById('prediction-form');
    if (!form) return;

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const skeleton = document.getElementById('prediction-skeleton');
        const realContent = document.getElementById('prediction-real-content');
        
        if (skeleton && realContent) {
            skeleton.classList.remove('hidden');
            realContent.style.opacity = '0';
        }

        const payload = {
            city: document.getElementById('input-city').value,
            pm25: parseFloat(document.getElementById('input-pm25').value),
            pm10: parseFloat(document.getElementById('input-pm10').value),
            no2: parseFloat(document.getElementById('input-no2').value),
            so2: parseFloat(document.getElementById('input-so2').value),
            co: parseFloat(document.getElementById('input-co').value),
            temp: parseFloat(document.getElementById('input-temp').value),
            humidity: parseFloat(document.getElementById('input-humidity').value),
            wind_speed: parseFloat(document.getElementById('input-wind').value),
            is_stubble: document.getElementById('check-stubble').checked ? 1 : 0,
            is_diwali: document.getElementById('check-diwali').checked ? 1 : 0
        };

        const startTime = performance.now();

        try {
            const response = await fetch('/api/predict', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });

            const latency = Math.round(performance.now() - startTime);
            const data = await response.json();

            if (data.status === 'success') {
                setTimeout(() => {
                    updatePredictionUI(data.prediction, latency);
                    if (skeleton && realContent) {
                        skeleton.classList.add('hidden');
                        realContent.style.opacity = '1';
                    }
                }, 250);
            }
        } catch (err) {
            console.error('API Error:', err);
            if (skeleton && realContent) {
                skeleton.classList.add('hidden');
                realContent.style.opacity = '1';
            }
        }
    });
}

// 6. Dynamic UI Update with Latency Badge
function updatePredictionUI(pred, latencyMs = 42) {
    const scoreText = document.getElementById('risk-score-text');
    const gaugeFill = document.getElementById('gauge-fill');
    const currentAqiText = document.getElementById('current-aqi-text');
    const costRecText = document.getElementById('cost-rec-text');
    const catBadge = document.getElementById('risk-category-badge');
    const advBanner = document.getElementById('advisory-banner');
    const advText = document.getElementById('advisory-text');
    const latencyBadge = document.getElementById('latency-badge');

    scoreText.innerText = `${pred.risk_percentage}%`;
    currentAqiText.innerText = pred.current_aqi;
    costRecText.innerText = pred.cost_matrix_recommendation;

    if (latencyBadge) {
        latencyBadge.innerHTML = `<i data-lucide="clock" class="icon-xs me-1"></i> ${latencyMs}ms`;
    }

    const circumference = 314;
    const offset = circumference - (pred.risk_score * circumference);
    gaugeFill.style.strokeDashoffset = offset;

    if (pred.risk_percentage >= 70) {
        gaugeFill.style.stroke = '#ef4444';
        catBadge.className = 'badge badge-danger';
        catBadge.innerText = `Severe Risk (${pred.category})`;
        advBanner.className = 'advisory-box advisory-red p-3 flex-align gap-3';
    } else if (pred.risk_percentage >= 40) {
        gaugeFill.style.stroke = '#f59e0b';
        catBadge.className = 'badge badge-warning';
        catBadge.innerText = `Moderate Warning (${pred.category})`;
        advBanner.className = 'advisory-box advisory-amber p-3 flex-align gap-3';
    } else {
        gaugeFill.style.stroke = '#10b981';
        catBadge.className = 'badge badge-success';
        catBadge.innerText = `Safe Limits (${pred.category})`;
        advBanner.className = 'advisory-box advisory-emerald p-3 flex-align gap-3';
    }

    advText.innerText = pred.advisory;

    if (pred.lstm_3day_forecast) {
        document.getElementById('fc-day1').innerText = `${pred.lstm_3day_forecast[0]} AQI`;
        document.getElementById('fc-day2').innerText = `${pred.lstm_3day_forecast[1]} AQI`;
        document.getElementById('fc-day3').innerText = `${pred.lstm_3day_forecast[2]} AQI`;
    }

    const factorsContainer = document.getElementById('factors-container');
    if (factorsContainer && pred.top_factors) {
        factorsContainer.innerHTML = pred.top_factors.map(f => `
            <div class="p-2 card-panel fs-xs flex-between">
                <span class="text-light">${f.feature}</span>
                <span class="badge badge-accent">${f.value}</span>
            </div>
        `).join('');
    }

    if (window.lucide) {
        lucide.createIcons();
    }
}

// 7. Chart.js 30-Day Historical Trend
async function initTrendChart(city = 'Delhi') {
    const ctx = document.getElementById('trendChart');
    if (!ctx) return;

    try {
        const response = await fetch(`/api/history/${city}`);
        const data = await response.json();

        if (trendChartInstance) {
            trendChartInstance.destroy();
        }

        trendChartInstance = new Chart(ctx, {
            type: 'line',
            data: {
                labels: data.dates,
                datasets: [
                    {
                        label: `${city} Recorded AQI`,
                        data: data.aqi_values,
                        borderColor: '#22d3ee',
                        backgroundColor: 'rgba(34, 211, 238, 0.08)',
                        borderWidth: 2.5,
                        fill: true,
                        tension: 0.35,
                        pointRadius: 3.5,
                        pointBackgroundColor: '#22d3ee'
                    },
                    {
                        label: 'Unhealthy Danger Threshold (200 AQI)',
                        data: Array(data.dates.length).fill(200),
                        borderColor: '#ef4444',
                        borderWidth: 1.5,
                        borderDash: [6, 6],
                        pointRadius: 0,
                        fill: false
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        labels: {
                            color: 'rgba(249, 250, 251, 0.8)',
                            font: { family: 'Inter', size: 12, weight: 500 },
                            usePointStyle: true,
                            boxWidth: 8
                        }
                    },
                    tooltip: {
                        backgroundColor: '#111827',
                        titleColor: '#f9fafb',
                        bodyColor: '#22d3ee',
                        borderColor: 'rgba(255, 255, 255, 0.1)',
                        borderWidth: 1,
                        padding: 10,
                        titleFont: { family: 'Inter', weight: 'bold' },
                        bodyFont: { family: 'Inter' }
                    }
                },
                scales: {
                    x: {
                        grid: { color: 'rgba(255, 255, 255, 0.04)' },
                        ticks: { color: 'rgba(249, 250, 251, 0.6)', font: { family: 'Inter', size: 11 } }
                    },
                    y: {
                        grid: { color: 'rgba(255, 255, 255, 0.04)' },
                        ticks: { color: 'rgba(249, 250, 251, 0.6)', font: { family: 'Inter', size: 11 } }
                    }
                }
            }
        });
    } catch (err) {
        console.error('Trend Chart Load Error:', err);
    }
}

function setupCityFilterButtons() {
    const buttons = document.querySelectorAll('.city-filter-btn');
    buttons.forEach(btn => {
        btn.addEventListener('click', () => {
            buttons.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            const city = btn.dataset.city;
            initTrendChart(city);
        });
    });
}
