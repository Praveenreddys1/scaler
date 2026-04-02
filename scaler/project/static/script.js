document.addEventListener('DOMContentLoaded', () => {
    // Elements
    const simulateBtn = document.getElementById('simulate-btn');
    const autoRunToggle = document.getElementById('auto-run-toggle');
    const difficultySelect = document.getElementById('difficulty-select');
    
    const obsType = document.getElementById('observation-type');
    const obsData = document.getElementById('observation-data');
    
    const agentAvatar = document.getElementById('agent-avatar');
    const agentAction = document.getElementById('agent-action');
    
    const outcomeMsg = document.getElementById('outcome-msg');
    const rewardAmount = document.getElementById('reward-amount');
    
    const logContainer = document.getElementById('log-container');
    const scoreTotal = document.getElementById('score-total');
    const successRate = document.getElementById('success-rate');

    // State
    let totalScore = 0;
    let attempts = 0;
    let successes = 0;
    let autoRunInterval = null;
    let isAnimating = false;

    // Trigger simulation
    const runSimulation = async () => {
        if (isAnimating) return;
        isAnimating = true;

        const difficulty = difficultySelect.value;
        
        // Reset UI to 'scanning'
        obsType.textContent = 'INTERCEPTING...';
        obsType.className = 'badge neutral';
        obsData.textContent = '...';
        
        agentAvatar.className = 'agent-avatar scanning';
        agentAction.textContent = 'ANALYZING';
        agentAction.className = 'value';
        
        outcomeMsg.textContent = 'Awaiting result...';
        outcomeMsg.className = 'feedback-msg';
        rewardAmount.textContent = '...';
        rewardAmount.className = 'reward-amount';

        try {
            const response = await fetch('/api/simulate', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ difficulty })
            });
            
            const data = await response.json();
            
            // Artificial delay to make animations look good
            setTimeout(() => {
                updateUI(data);
                isAnimating = false;
            }, 600);
            
        } catch (error) {
            console.error('Simulation error:', error);
            isAnimating = false;
            if (autoRunToggle.checked) {
                autoRunToggle.checked = false;
                clearInterval(autoRunInterval);
            }
        }
    };

    const updateUI = (data) => {
        // 1. Observation
        const typeStr = data.observation.type;
        obsType.textContent = typeStr.replace('_', ' ');
        obsType.className = `badge ${typeStr === 'normal' || typeStr === 'http_request' ? 'neutral' : 'danger'}`;
        obsData.textContent = JSON.stringify(data.observation, null, 2);

        // 2. Agent Action
        agentAvatar.className = 'agent-avatar'; // stop scan
        agentAction.textContent = data.action_taken;
        
        if (data.action_taken === 'ALLOW') {
            agentAction.className = 'value action-success';
            agentAvatar.style.borderColor = 'var(--success)';
            agentAvatar.querySelector('.eye').style.background = 'var(--success)';
            agentAvatar.querySelector('.eye').style.boxShadow = '0 0 20px var(--success)';
        } else {
            agentAction.className = 'value action-error';
            agentAvatar.style.borderColor = 'var(--error)';
            agentAvatar.querySelector('.eye').style.background = 'var(--error)';
            agentAvatar.querySelector('.eye').style.boxShadow = '0 0 20px var(--error)';
        }

        // Return agent color to normal after 1.5s
        setTimeout(() => {
            agentAvatar.style.borderColor = 'var(--primary)';
            agentAvatar.querySelector('.eye').style.background = 'var(--primary)';
            agentAvatar.querySelector('.eye').style.boxShadow = '0 0 20px var(--primary)';
        }, 1500);

        // 3. Outcome
        outcomeMsg.textContent = data.feedback;
        outcomeMsg.className = `feedback-msg ${data.success ? 'success' : 'error'}`;
        
        const rewardSign = data.reward > 0 ? '+' : '';
        rewardAmount.textContent = `${rewardSign}${data.reward}`;
        rewardAmount.className = `reward-amount ${data.reward > 0 ? 'text-positive' : 'text-negative'}`;

        // 4. Stats
        attempts++;
        if (data.success) successes++;
        totalScore += data.reward;
        
        scoreTotal.textContent = totalScore;
        successRate.textContent = `${Math.round((successes / attempts) * 100)}%`;

        // 5. Log Entry
        addLogEntry(data);
    };

    const addLogEntry = (data) => {
        const entry = document.createElement('div');
        entry.className = `log-entry ${data.success ? 'success' : 'error'}`;
        
        const time = new Date().toLocaleTimeString();
        
        entry.innerHTML = `
            <div class="log-entry-header">
                <span>[${time}] ${data.observation.type}</span>
                <span>Reward: ${data.reward > 0 ? '+' : ''}${data.reward}</span>
            </div>
            <div class="log-entry-body">
                Agent: ${data.action_taken} | Expected: ${data.expected_action}
            </div>
        `;
        
        logContainer.prepend(entry);
        
        // Keep only last 20 logs
        if (logContainer.children.length > 20) {
            logContainer.removeChild(logContainer.lastChild);
        }
    };

    // Events
    simulateBtn.addEventListener('click', runSimulation);
    
    autoRunToggle.addEventListener('change', (e) => {
        if (e.target.checked) {
            simulateBtn.disabled = true;
            simulateBtn.style.opacity = '0.5';
            runSimulation(); // run immediate
            autoRunInterval = setInterval(() => {
                if (!isAnimating) runSimulation();
            }, 2500); // Trigger every 2.5s
        } else {
            simulateBtn.disabled = false;
            simulateBtn.style.opacity = '1';
            clearInterval(autoRunInterval);
        }
    });
});
