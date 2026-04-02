document.addEventListener('DOMContentLoaded', () => {

    const agentToggle = document.getElementById('agent-active-toggle');
    const agentMsg = document.getElementById('agent-status-msg');
    const forceScenario = document.getElementById('force-scenario');
    const refreshBtn = document.getElementById('refresh-logs');
    const logsBody = document.getElementById('logs-body');

    // Fetch initial config
    const loadConfig = async () => {
        try {
            const res = await fetch('/api/admin/config');
            const data = await res.json();
            
            agentToggle.checked = data.is_active;
            updateAgentMessage(data.is_active);
            forceScenario.value = data.forced_scenario || 'random';
            
        } catch (e) {
            console.error("Failed to load config", e);
        }
    };

    // Update agent message visually
    const updateAgentMessage = (isActive) => {
        if (isActive) {
            agentMsg.textContent = 'Agent acts normally based on its rule logic.';
            agentMsg.className = 'alert-box badge neutral';
        } else {
            agentMsg.textContent = 'BYPASS MODE: Agent guarantees ALLOW for everything.';
            agentMsg.className = 'alert-box badge danger';
        }
    };

    // Save config
    const saveConfig = async () => {
        const payload = {
            is_active: agentToggle.checked,
            forced_scenario: forceScenario.value
        };
        try {
            await fetch('/api/admin/config', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            updateAgentMessage(agentToggle.checked);
        } catch (e) {
            console.error("Failed to save config", e);
        }
    };

    // Load logs table
    const loadLogs = async () => {
        logsBody.innerHTML = '<tr><td colspan="7" class="loading-state">Refreshing Database...</td></tr>';
        try {
            const res = await fetch('/api/admin/logs?limit=50');
            const data = await res.json();
            
            if (data.length === 0) {
                logsBody.innerHTML = '<tr><td colspan="7" class="loading-state">No simulation records found. Run the dashboard first!</td></tr>';
                return;
            }

            logsBody.innerHTML = '';
            
            data.forEach(log => {
                const tr = document.createElement('tr');
                tr.className = log.success ? 'row-success' : 'row-error';
                
                // Format timestamp
                const d = new Date(log.timestamp);
                const timeStr = `${d.getHours()}:${String(d.getMinutes()).padStart(2, '0')}:${String(d.getSeconds()).padStart(2, '0')}`;
                
                tr.innerHTML = `
                    <td style="color:var(--text-muted)">#${log.id}</td>
                    <td>${timeStr}</td>
                    <td style="font-family:var(--font-mono); font-size: 12px;">${log.attack_type.toUpperCase()}</td>
                    <td style="font-weight: bold; color: ${log.agent_action === 'ALLOW' ? '#ffaa00' : 'var(--primary)'}">${log.agent_action}</td>
                    <td style="color:var(--text-muted)">${log.expected_action}</td>
                    <td style="${log.reward > 0 ? 'color:var(--success)' : 'color:var(--error)'}">${log.reward > 0 ? '+' : ''}${log.reward}</td>
                    <td>${log.success ? '✅ Correct' : '❌ Failed'}</td>
                `;
                logsBody.appendChild(tr);
            });
        } catch (e) {
            logsBody.innerHTML = '<tr><td colspan="7" class="loading-state" style="color:var(--error)">Error fetching database!</td></tr>';
        }
    };

    // Event Listeners
    agentToggle.addEventListener('change', saveConfig);
    forceScenario.addEventListener('change', saveConfig);
    refreshBtn.addEventListener('click', loadLogs);

    // Initial loads
    loadConfig();
    loadLogs();
});
