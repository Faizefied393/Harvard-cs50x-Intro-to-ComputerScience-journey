// ── Dark Mode ────────────────────────────────────
const html = document.documentElement;
const toggleBtn = document.getElementById('themeToggle');

const savedTheme = localStorage.getItem('theme') || 'dark';
html.setAttribute('data-theme', savedTheme);
if (toggleBtn) toggleBtn.textContent = savedTheme === 'dark' ? '🌙' : '☀️';

if (toggleBtn) {
    toggleBtn.addEventListener('click', () => {
        const current = html.getAttribute('data-theme');
        const next = current === 'dark' ? 'light' : 'dark';
        html.setAttribute('data-theme', next);
        localStorage.setItem('theme', next);
        toggleBtn.textContent = next === 'dark' ? '🌙' : '☀️';
    });
}

// ── Dashboard Chart ──────────────────────────────
if (typeof weekData !== 'undefined') {
    const canvas = document.getElementById('weekChart');
    if (canvas) {
        const statusColors = {
            'Complete': '#3fb950',
            'In Progress': '#d29922',
            'Not Started': '#30363d'
        };
        const labels = weekData.map(w => `W${w.week_number}`);
        const colors = weekData.map(w => statusColors[w.status] || '#30363d');

        const ctx = canvas.getContext('2d');
        const isDark = html.getAttribute('data-theme') === 'dark';

        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Week Status',
                    data: weekData.map(w => w.status === 'Complete' ? 3 : w.status === 'In Progress' ? 2 : 1),
                    backgroundColor: colors,
                    borderRadius: 6,
                    borderSkipped: false,
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        callbacks: {
                            label: (ctx) => {
                                const statuses = ['', 'Not Started', 'In Progress', 'Complete'];
                                return statuses[ctx.raw] || '';
                            }
                        }
                    }
                },
                scales: {
                    y: {
                        display: false,
                        min: 0, max: 3
                    },
                    x: {
                        grid: { display: false },
                        ticks: {
                            color: '#8b949e',
                            font: { family: "'JetBrains Mono', monospace", size: 11 }
                        },
                        border: { display: false }
                    }
                }
            }
        });
    }
}

// ── Concept Checkboxes (localStorage) ───────────
document.querySelectorAll('.concept-check').forEach(cb => {
    const key = 'concept-' + cb.dataset.key;
    if (localStorage.getItem(key) === 'true') {
        cb.checked = true;
        cb.closest('.concept-item').style.opacity = '0.5';
        cb.closest('.concept-item').style.textDecoration = 'line-through';
    }
    cb.addEventListener('change', () => {
        localStorage.setItem(key, cb.checked);
        const item = cb.closest('.concept-item');
        item.style.opacity = cb.checked ? '0.5' : '1';
        item.style.textDecoration = cb.checked ? 'line-through' : 'none';
    });
});

// ── Auto-dismiss flash messages ──────────────────
document.querySelectorAll('.flash').forEach(el => {
    setTimeout(() => {
        el.style.transition = 'opacity 0.5s';
        el.style.opacity = '0';
        setTimeout(() => el.remove(), 500);
    }, 3500);
});
