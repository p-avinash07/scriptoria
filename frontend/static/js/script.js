document.addEventListener('DOMContentLoaded', () => {
    // --- Mobile Navigation Toggle ---
    const menuToggle = document.querySelector('.mobile-menu-toggle');
    const navLinks = document.querySelector('.nav-links');

    if (menuToggle) {
        menuToggle.addEventListener('click', () => {
            navLinks.classList.toggle('active');
            const bars = menuToggle.querySelectorAll('.bar');
            bars.forEach(bar => bar.classList.toggle('change'));
        });
    }

    // --- Tab Switching Logic ---
    const tabs = document.querySelectorAll('.tab-btn');
    const contents = document.querySelectorAll('.tab-content');

    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            tabs.forEach(t => t.classList.remove('active'));
            contents.forEach(c => c.classList.remove('active'));

            tab.classList.add('active');
            const target = tab.getAttribute('data-tab');
            const targetContent = document.getElementById(`${target}-view`);
            if (targetContent) {
                targetContent.classList.add('active');
            }
        });
    });

    // --- Role Mode Selector UI Updates ---
    const directorModeSelect = document.getElementById('director-mode');
    const activeBadge = document.getElementById('active-mode-badge');
    const modeDescText = document.getElementById('mode-desc-text');
    const btnText = document.querySelector('.btn-text');
    const mainOutputLabel = document.getElementById('main-output-label');
    const tabScreenplayBtn = document.getElementById('tab-screenplay-btn');

    function updateRoleUI(role) {
        const mode = (role || 'writer').toLowerCase();
        if (!activeBadge || !modeDescText) return;

        activeBadge.className = 'mode-badge';

        if (mode === 'producer') {
            activeBadge.classList.add('active-producer');
            activeBadge.textContent = '💼 Producer Mode Active';
            modeDescText.textContent = 'Calculates production budget, line-item expenses, crew sizes, and financial risk breakdown.';
            if (btnText) btnText.textContent = 'Generate Producer Budget';
            if (mainOutputLabel) mainOutputLabel.textContent = 'Producer Financial Breakdown';
            if (tabScreenplayBtn) tabScreenplayBtn.textContent = '💼 Financial Breakdown';
        } else if (mode === 'director') {
            activeBadge.classList.add('active-director');
            activeBadge.textContent = '🎥 Director Mode Active';
            modeDescText.textContent = 'Generates Director Visual Vision, color palette, camera angles, blocking, and atmospheric tone.';
            if (btnText) btnText.textContent = 'Generate Director Vision';
            if (mainOutputLabel) mainOutputLabel.textContent = 'Director Visual Vision';
            if (tabScreenplayBtn) tabScreenplayBtn.textContent = '🎥 Visual Vision';
        } else {
            activeBadge.classList.add('active-writer');
            activeBadge.textContent = '✍️ Writer Mode Active';
            modeDescText.textContent = 'Generates Hollywood-standard screenplay formatted script with dialogue & scene headings.';
            if (btnText) btnText.textContent = 'Generate Screenplay';
            if (mainOutputLabel) mainOutputLabel.textContent = 'Generated Screenplay';
            if (tabScreenplayBtn) tabScreenplayBtn.textContent = '✍️ Screenplay';
        }
    }

    if (directorModeSelect) {
        directorModeSelect.addEventListener('change', (e) => {
            updateRoleUI(e.target.value);
        });
        updateRoleUI(directorModeSelect.value);
    }

    // --- Session Restoration ---
    async function restoreSession() {
        try {
            const res = await fetch('/api/session');
            const data = await res.json();

            if (data.generated_content && data.generated_content.screenplay) {
                const content = data.generated_content;
                document.getElementById('screenplay-text').textContent = content.screenplay;
                document.getElementById('output-panel').classList.remove('hidden');

                if (content.analysis) {
                    renderChart(content.analysis, document.getElementById('analysis-chart'));
                }

                if (content.shotlist) {
                    renderShotList(content.shotlist, document.getElementById('shotlist-container'));
                }

                if (content.budget_summary || content.line_items) {
                    renderProducerBudget(content, document.getElementById('producer-container'));
                }
            }

            if (data.preferences) {
                if (data.preferences.story) document.getElementById('story-input').value = data.preferences.story;
                if (data.preferences.role) {
                    document.getElementById('director-mode').value = data.preferences.role;
                    updateRoleUI(data.preferences.role);
                }
                if (data.preferences.language) document.getElementById('language-select').value = data.preferences.language;
                if (data.preferences.style) document.getElementById('style-select').value = data.preferences.style;
            }
        } catch (e) {
            console.log("No previous session found or error restoring.", e);
        }
    }

    restoreSession();

    // --- Generator Logic ---
    const generateBtn = document.getElementById('generate-btn');
    const storyInput = document.getElementById('story-input');
    const languageSelect = document.getElementById('language-select');
    const styleSelect = document.getElementById('style-select');
    const outputPanel = document.getElementById('output-panel');
    const screenplayText = document.getElementById('screenplay-text');
    const spinner = document.querySelector('.loader-spinner');

    if (generateBtn) {
        const btnContainer = generateBtn.parentElement;
        const newProjectBtn = document.createElement('a');
        newProjectBtn.href = "#";
        newProjectBtn.textContent = "Start New Project";
        newProjectBtn.className = "reset-link";
        newProjectBtn.style.cssText = "display: block; text-align: center; margin-top: 1rem; color: var(--text-secondary); font-size: 0.9rem; text-decoration: none;";

        newProjectBtn.addEventListener('click', async (e) => {
            e.preventDefault();
            if (confirm("Start a new project? This will clear your current workspace.")) {
                try {
                    await fetch('/api/reset', { method: 'POST' });
                    window.location.reload();
                } catch (err) {
                    console.error("Reset failed", err);
                }
            }
        });

        btnContainer.appendChild(newProjectBtn);

        generateBtn.addEventListener('click', async () => {
            const story = storyInput.value.trim();
            if (!story) {
                alert("Please enter a story concept or scene prompt first.");
                return;
            }

            const currentRole = directorModeSelect.value.toLowerCase();

            // UI Loading State
            outputPanel.classList.remove('hidden');
            spinner.classList.remove('hidden');
            btnText.textContent = "Processing...";
            generateBtn.disabled = true;

            screenplayText.textContent = `Initializing AI ${currentRole.toUpperCase()} process...`;
            document.getElementById('analysis-chart').innerHTML = '<p class="placeholder-text">Analyzing scene emotion...</p>';
            document.getElementById('shotlist-container').innerHTML = '<p class="placeholder-text">Generating visual shot list...</p>';
            document.getElementById('producer-container').innerHTML = '<p class="placeholder-text">Calculating budget & production line items...</p>';

            try {
                const response = await fetch('/api/generate_screenplay', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        story: story,
                        mode: currentRole,
                        language: languageSelect.value,
                        style: styleSelect.value
                    })
                });

                const data = await response.json();

                if (data.error) {
                    throw new Error(data.error);
                }

                const rawContent = data.content || "No content generated.";
                screenplayText.textContent = rawContent;

                // Render Producer Budget if present
                if (data.budget_summary || data.line_items || currentRole === 'producer') {
                    renderProducerBudget(data, document.getElementById('producer-container'));
                    if (currentRole === 'producer') {
                        // Switch to Producer tab
                        const producerTabBtn = document.getElementById('tab-producer-btn');
                        if (producerTabBtn) producerTabBtn.click();
                    }
                }

                // If Director mode with visual palette
                if (data.visual_palette) {
                    appendDirectorPalette(data.visual_palette, screenplayText);
                }

                // Trigger parallel analysis and shotlist generation
                await Promise.all([
                    fetchAnalysis(rawContent),
                    fetchShotList(rawContent),
                    currentRole !== 'producer' ? fetchProducerBreakdown(rawContent) : Promise.resolve()
                ]);

            } catch (error) {
                console.error(error);
                screenplayText.textContent = `Error: ${error.message}`;
                alert("Generation failed. Please check your connection or API key.");
            } finally {
                spinner.classList.add('hidden');
                updateRoleUI(currentRole);
                generateBtn.disabled = false;
            }
        });
    }

    // --- Export Logic ---
    const exportBtns = document.querySelectorAll('.export-btn');
    exportBtns.forEach(btn => {
        btn.addEventListener('click', async () => {
            const content = document.getElementById('screenplay-text').textContent;
            if (!content || content.includes("Initializing")) {
                alert("No output generated to export.");
                return;
            }

            const format = btn.getAttribute('data-format');
            const originalText = btn.textContent;

            try {
                btn.textContent = "Downloading...";
                btn.disabled = true;

                const response = await fetch('/api/export', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ content: content, format: format })
                });

                if (!response.ok) throw new Error("Export failed");

                const blob = await response.blob();
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = `scriptoria_output.${format}`;
                document.body.appendChild(a);
                a.click();
                window.URL.revokeObjectURL(url);
                a.remove();
            } catch (e) {
                console.error(e);
                alert("Failed to export document.");
            } finally {
                btn.textContent = originalText;
                btn.disabled = false;
            }
        });
    });

    // --- Fetchers ---
    async function fetchAnalysis(screenplay) {
        try {
            const chartContainer = document.getElementById('analysis-chart');
            const res = await fetch('/api/analyze_screenplay', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ screenplay })
            });

            const data = await res.json();
            if (data.analysis && data.analysis.length > 0) {
                renderChart(data.analysis, chartContainer);
            } else if (data.error) {
                chartContainer.innerHTML = `<p class="placeholder-text" style="color: #ff6b6b;">Emotional Analysis: ${data.error}</p>`;
            } else {
                chartContainer.innerHTML = '<p class="placeholder-text">Emotional analysis completed.</p>';
            }
        } catch (e) {
            console.error(e);
            document.getElementById('analysis-chart').innerHTML = '<p class="placeholder-text">Analysis unavailable.</p>';
        }
    }

    async function fetchShotList(screenplay) {
        try {
            const container = document.getElementById('shotlist-container');
            const res = await fetch('/api/generate_shotlist', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ screenplay })
            });

            const data = await res.json();
            if (data.shot_list && data.shot_list.length > 0) {
                renderShotList(data.shot_list, container);
            } else if (data.error) {
                container.innerHTML = `<p class="placeholder-text" style="color: #ff6b6b;">Shot List: ${data.error}</p>`;
            } else {
                container.innerHTML = '<p class="placeholder-text">Shot list completed.</p>';
            }
        } catch (e) {
            console.error(e);
            document.getElementById('shotlist-container').innerHTML = '<p class="placeholder-text">Shot list unavailable.</p>';
        }
    }

    async function fetchProducerBreakdown(screenplay) {
        try {
            const container = document.getElementById('producer-container');
            const res = await fetch('/api/producer_breakdown', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ screenplay })
            });
            const data = await res.json();
            if (data.budget_summary || data.line_items) {
                renderProducerBudget(data, container);
            } else if (data.error) {
                container.innerHTML = `<p class="placeholder-text" style="color: #ff6b6b;">Producer Breakdown: ${data.error}</p>`;
            }
        } catch (e) {
            console.error(e);
        }
    }

    // --- Rendering Helpers ---

    function renderProducerBudget(data, container) {
        if (!container) return;
        container.innerHTML = '';

        const summary = data.budget_summary || {};
        const items = data.line_items || [];
        const risks = data.risks || [];

        const headerDiv = document.createElement('div');
        headerDiv.className = 'producer-header';
        headerDiv.innerHTML = `
            <h3>💼 Film Production & Financial Budget Breakdown</h3>
            <span class="mode-badge active-producer">Official Estimate</span>
        `;
        container.appendChild(headerDiv);

        // Metric Cards Grid
        const gridDiv = document.createElement('div');
        gridDiv.className = 'producer-summary-grid';
        gridDiv.innerHTML = `
            <div class="metric-card">
                <span class="metric-label">💰 Est. Total Budget</span>
                <span class="metric-value">${summary.total_budget || '$150,000'}</span>
            </div>
            <div class="metric-card">
                <span class="metric-label">📅 Shooting Days</span>
                <span class="metric-value">${summary.shooting_days || '10-14 Days'}</span>
            </div>
            <div class="metric-card">
                <span class="metric-label">🎭 Cast Size</span>
                <span class="metric-value">${summary.cast_count || '3-5 Actors'}</span>
            </div>
            <div class="metric-card">
                <span class="metric-label">🎥 Crew Count</span>
                <span class="metric-value">${summary.crew_count || '12-18 Crew'}</span>
            </div>
        `;
        container.appendChild(gridDiv);

        // Line Item Financial Table
        if (items.length > 0) {
            const tableTitle = document.createElement('h4');
            tableTitle.style.cssText = "color: var(--text-primary); margin-top: 1rem;";
            tableTitle.textContent = "Itemized Budget Allocation";
            container.appendChild(tableTitle);

            const tableWrapper = document.createElement('div');
            tableWrapper.className = 'financial-table-wrapper';
            
            let tableHTML = `
                <table class="financial-table">
                    <thead>
                        <tr>
                            <th>Category / Department</th>
                            <th>Est. Cost</th>
                            <th>Allocation Notes</th>
                        </tr>
                    </thead>
                    <tbody>
            `;

            items.forEach(item => {
                tableHTML += `
                    <tr>
                        <td style="font-weight: 600;">${item.category || 'Production'}</td>
                        <td class="cost-highlight">${item.cost || '-'}</td>
                        <td style="color: var(--text-secondary);">${item.notes || '-'}</td>
                    </tr>
                `;
            });

            tableHTML += `</tbody></table>`;
            tableWrapper.innerHTML = tableHTML;
            container.appendChild(tableWrapper);
        }

        // Risk Matrix
        if (risks.length > 0) {
            const riskTitle = document.createElement('h4');
            riskTitle.style.cssText = "color: var(--text-primary); margin-top: 1rem;";
            riskTitle.textContent = "Production Risk Assessment & Mitigation";
            container.appendChild(riskTitle);

            const riskMatrix = document.createElement('div');
            riskMatrix.className = 'risk-matrix';

            risks.forEach(r => {
                const impactClass = r.impact?.toLowerCase() === 'high' ? 'impact-high' : (r.impact?.toLowerCase() === 'medium' ? 'impact-medium' : 'impact-low');
                const card = document.createElement('div');
                card.className = 'risk-card';
                card.innerHTML = `
                    <div>
                        <strong style="color: #ffffff;">${r.risk || 'Risk'}</strong>
                        <p style="font-size: 0.85rem; color: var(--text-secondary); margin-top: 0.25rem;">Mitigation: ${r.mitigation || 'N/A'}</p>
                    </div>
                    <span class="risk-impact-badge ${impactClass}">${r.impact || 'Low'} Impact</span>
                `;
                riskMatrix.appendChild(card);
            });

            container.appendChild(riskMatrix);
        }
    }

    function appendDirectorPalette(palette, targetEl) {
        if (!Array.isArray(palette) || palette.length === 0) return;
        const paletteContainer = document.createElement('div');
        paletteContainer.style.cssText = "margin-top: 1.5rem; padding-top: 1rem; border-top: 1px dashed var(--glass-border);";
        paletteContainer.innerHTML = `<h4 style="color: var(--accent-red); margin-bottom: 0.5rem;">🎨 Director's Color Palette & Lighting Tone</h4>`;

        const chipsDiv = document.createElement('div');
        chipsDiv.className = 'palette-chips';

        palette.forEach(color => {
            const chip = document.createElement('div');
            chip.className = 'palette-chip';
            chip.style.background = color.includes('#') ? color.match(/#[0-9A-Fa-f]{6}/)?.[0] || '#222' : 'linear-gradient(135deg, #ff3366, #00f2fe)';
            chip.textContent = color;
            chipsDiv.appendChild(chip);
        });

        paletteContainer.appendChild(chipsDiv);
        targetEl.appendChild(paletteContainer);
    }

    function renderChart(analysisData, container) {
        container.innerHTML = '';
        if (!Array.isArray(analysisData) || analysisData.length === 0) {
            container.innerHTML = '<p class="placeholder-text">No emotional data available.</p>';
            return;
        }

        analysisData.forEach(scene => {
            const barContainer = document.createElement('div');
            barContainer.className = 'viz-bar-container';

            const heightPerf = Math.min(100, Math.max(10, (scene.intensity / 5) * 100));
            const bar = document.createElement('div');
            bar.className = 'viz-bar';
            bar.style.height = `${heightPerf}%`;
            bar.setAttribute('data-tooltip', `Scene ${scene.scene_number || '?'}: ${scene.dominant_emotion || 'Emotion'} (${scene.intensity}/5)`);

            const label = document.createElement('div');
            label.className = 'viz-label';
            label.innerText = `Sc ${scene.scene_number || '?'}`;

            barContainer.appendChild(bar);
            barContainer.appendChild(label);
            container.appendChild(barContainer);
        });
    }

    function renderShotList(shotData, container) {
        container.innerHTML = '';

        if (!Array.isArray(shotData) || shotData.length === 0) {
            container.innerHTML = '<p class="placeholder-text">No shot list generated.</p>';
            return;
        }

        shotData.forEach(sceneGroup => {
            const sceneWrapper = document.createElement('div');
            sceneWrapper.className = 'scene-wrapper';
            sceneWrapper.style.gridColumn = '1 / -1';

            const title = document.createElement('h4');
            title.className = 'scene-title';
            title.innerText = `Scene ${sceneGroup.scene || '?'}`;
            sceneWrapper.appendChild(title);

            const grid = document.createElement('div');
            grid.className = 'shotlist-grid';

            const shots = sceneGroup.shots || [];
            shots.forEach(shot => {
                const card = document.createElement('div');
                card.className = 'shot-card';
                card.innerHTML = `
                    <div class="shot-header">
                        <span class="shot-type-badge">${shot.type || 'SHOT'}</span>
                        <span class="shot-movement">${shot.movement || ''}</span>
                    </div>
                    <p class="shot-desc">${shot.description || 'No description'}</p>
                    <p class="shot-mood">${shot.mood || ''}</p>
                `;
                grid.appendChild(card);
            });

            sceneWrapper.appendChild(grid);
            container.appendChild(sceneWrapper);
        });
    }

    // Scroll Animations
    const observerOptions = { threshold: 0.1 };
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('visible');
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);

    document.querySelectorAll('.feature-card, .hero-content, .hero-visual, .studio-section').forEach(el => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(20px)';
        el.style.transition = 'opacity 0.6s ease-out, transform 0.6s ease-out';
        observer.observe(el);
    });

    const style = document.createElement('style');
    style.innerHTML = `.visible { opacity: 1 !important; transform: translateY(0) !important; }`;
    document.head.appendChild(style);
});
