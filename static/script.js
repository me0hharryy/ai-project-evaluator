document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('evaluation-form');
    const input = document.getElementById('repo-url');
    const analyzeBtn = document.getElementById('analyze-btn');
    const btnText = analyzeBtn.querySelector('span');
    const btnLoader = document.getElementById('btn-loader');
    const errorMessage = document.getElementById('error-message');
    
    const landingView = document.getElementById('landing-view');
    const dashboardView = document.getElementById('dashboard-view');
    const newSearchBtn = document.getElementById('new-search-btn');

    // Dashboard Elements
    const dRepoName = document.getElementById('display-repo-name');
    const dTagLang = document.getElementById('tag-language');
    const dTagStars = document.getElementById('tag-stars');
    const dTagForks = document.getElementById('tag-forks');
    const dTagLicense = document.getElementById('tag-license');
    
    const dAiSummary = document.getElementById('display-ai-summary');
    const dSkillScore = document.getElementById('display-skill-score');
    const scoreRing = document.getElementById('score-ring');
    const dScoreBreakdown = document.getElementById('score-breakdown-container');
    
    const dSustBadge = document.getElementById('display-sustainability');
    const dSustReason = document.getElementById('display-sustainability-reason');
    const dUpdatedAt = document.getElementById('display-updated-at');

    const dStatCommits = document.getElementById('stat-commits');
    const dStatContribs = document.getElementById('stat-contributors');
    const dStatResolution = document.getElementById('stat-resolution');
    const dStatOpenIssues = document.getElementById('stat-open-issues');

        const dTechBar = document.getElementById('tech-stack-bar');
    const dTechLegend = document.getElementById('tech-stack-legend');
    
    const dCalendarGrid = document.getElementById('calendar-grid');

    // A minimal B&W compatible color palette for the tech stack
    const monoPalette = ['#FFFFFF', '#C0C0C0', '#808080', '#505050', '#303030'];

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const url = input.value.trim();
        if (!url) return;

        // Reset state
        errorMessage.textContent = '';
        btnText.style.display = 'none';
        btnLoader.style.display = 'block';
        analyzeBtn.disabled = true;

        try {
            const response = await fetch('/api/evaluate', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ url })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'Failed to evaluate repository');
            }

            // Populate Data
            populateDashboard(data);

            // Switch Views
            landingView.style.display = 'none';
            dashboardView.style.display = 'block';

            // Animate Score Ring
            animateScore(data.skill_score);
            
            // Typewriter effect for AI summary
            typeWriter(dAiSummary, data.ai_summary, 0);

        } catch (error) {
            errorMessage.textContent = error.message;
        } finally {
            btnText.style.display = 'block';
            btnLoader.style.display = 'none';
            analyzeBtn.disabled = false;
        }
    });

    newSearchBtn.addEventListener('click', () => {
        dashboardView.style.display = 'none';
        landingView.style.display = 'flex';
        input.value = '';
        input.focus();
        
        // Reset state
        const radius = scoreRing.r.baseVal.value;
        const circumference = radius * 2 * Math.PI;
        scoreRing.style.strokeDashoffset = circumference;
        dSkillScore.textContent = '0';
        dAiSummary.textContent = '';
        dTechBar.innerHTML = '';
        dTechLegend.innerHTML = '';
        dScoreBreakdown.innerHTML = '';
        dCalendarGrid.innerHTML = '';
    });

    function populateDashboard(data) {
        const meta = data.metadata;
        
        // Header
        dRepoName.textContent = `${meta.owner}/${meta.name}`;
        dTagLang.textContent = meta.language || 'Mixed';
        dTagStars.textContent = `★ ${meta.stars.toLocaleString()}`;
        dTagForks.textContent = `⑂ ${meta.forks.toLocaleString()}`;
        dTagLicense.textContent = meta.license;
        
        // Detailed Stats
        dStatCommits.textContent = meta.commits_last_30;
        dStatContribs.textContent = meta.active_contributors;
        dStatResolution.textContent = meta.avg_resolution_days > 0 ? `${meta.avg_resolution_days} days` : 'N/A';
        dStatOpenIssues.textContent = meta.open_issues.toLocaleString();

        // Sustainability
        dSustBadge.textContent = data.sustainability_prediction;
        dSustReason.textContent = data.sustainability_reason || '';
        
        const date = new Date(meta.updated_at);
        dUpdatedAt.textContent = isNaN(date.getTime()) ? 'Unknown' : date.toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric' });
        
        // Parse Tech Stack Breakdown
        dTechBar.innerHTML = '';
        dTechLegend.innerHTML = '';
        
        meta.languages.forEach((lang, index) => {
            const color = monoPalette[index % monoPalette.length];
            
            // Render Bar Segment
            const segment = document.createElement('div');
            segment.className = 'tech-segment';
            segment.style.width = `${lang.percentage}%`;
            segment.style.backgroundColor = color;
            segment.title = `${lang.name}: ${lang.percentage}%`;
            dTechBar.appendChild(segment);
            
            // Render Legend Item
            const legendItem = document.createElement('div');
            legendItem.className = 'tech-legend-item';
            legendItem.innerHTML = `
                <div class="tech-legend-color" style="background-color: ${color}"></div>
                <span>${lang.name} ${lang.percentage}%</span>
            `;
            dTechLegend.appendChild(legendItem);
        });

        // Parse Score Breakdown
        dScoreBreakdown.innerHTML = '';
        data.score_breakdown.forEach(point => {
            const el = document.createElement('div');
            el.className = 'score-point';
            el.innerHTML = `
                <span class="score-point-label">${point.label}</span>
                <span class="score-point-value">${point.value}</span>
            `;
            dScoreBreakdown.appendChild(el);
        });
        
        // Render Calendar Grid
        dCalendarGrid.innerHTML = '';
        if (meta.contribution_matrix) {
            // Group by col/row logic implies rendering downwards then across.
            // Since CSS grid auto-flows across columns by default, we explicitly set grid flows or just append linear.
            // By specifying columns, it flows row by row. But GitHub is col by col.
            // Let's change grid layout dynamically or just append since we sized it.
            // Actually, CSS grid default is row-major. So let's re-sort matrix to row-major, or change CSS to `grid-auto-flow: column;`
            
            dCalendarGrid.style.gridAutoFlow = 'column';
            
            meta.contribution_matrix.forEach(day => {
                const cell = document.createElement('div');
                cell.className = 'calendar-cell';
                cell.setAttribute('data-level', day.level);
                
                // Format nice date string
                const d = new Date(day.date);
                const niceDate = isNaN(d) ? day.date : d.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
                
                const tooltipText = day.count === 0 ? `No commits on ${niceDate}` : `${day.count} commits on ${niceDate}`;
                cell.setAttribute('data-tooltip', tooltipText);
                
                dCalendarGrid.appendChild(cell);
            });
        }
    }

    function animateScore(targetScore) {
        // SVG Circle animation
        const radius = scoreRing.r.baseVal.value;
        const circumference = radius * 2 * Math.PI;
        
        scoreRing.style.strokeDasharray = `${circumference} ${circumference}`;
        
        const offset = circumference - (targetScore / 100) * circumference;
        scoreRing.getBoundingClientRect();
        scoreRing.style.strokeDashoffset = offset;

        // Number counter animation
        let current = 0;
        const duration = 1500;
        const steps = 60;
        const increment = targetScore / steps;
        const stepTime = Math.abs(Math.floor(duration / steps));
        
        const timer = setInterval(() => {
            current += increment;
            if (current >= targetScore) {
                dSkillScore.textContent = Math.round(targetScore);
                clearInterval(timer);
            } else {
                dSkillScore.textContent = Math.round(current);
            }
        }, stepTime);
    }

    function typeWriter(element, text, index) {
        if (index === 0) {
            element.textContent = '';
        }
        if (index < text.length) {
            element.textContent += text.charAt(index);
            setTimeout(() => typeWriter(element, text, index + 1), 15);
        }
    }
});
