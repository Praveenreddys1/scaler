import sqlite3
import json
from datetime import datetime
from flask import Flask, render_template, request, jsonify
from env import CyberEnv
from agent import CyberAgent

app = Flask(__name__)

# Initialize single instances of the agent and a default environment
agent = CyberAgent()
environments = {
    'beginner': CyberEnv(difficulty='beginner'),
    'intermediate': CyberEnv(difficulty='intermediate'),
    'advanced': CyberEnv(difficulty='advanced')
}

DB_NAME = 'simulations.db'

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            difficulty TEXT,
            attack_type TEXT,
            agent_action TEXT,
            expected_action TEXT,
            reward INTEGER,
            success BOOLEAN,
            payload TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/admin')
def admin():
    return render_template('admin.html')

@app.route('/api/simulate', methods=['POST'])
def simulate():
    data = request.json or {}
    difficulty = data.get('difficulty', 'beginner')
    if difficulty not in environments:
        difficulty = 'beginner'
        
    env = environments[difficulty]
    observation = env.reset()
    action = agent.choose_action(observation)
    action_name = [k for k, v in agent.ACTIONS.items() if v == action][0]
    next_state, reward, done, info = env.step(action)
    correct_action_name = [k for k, v in agent.ACTIONS.items() if v == info['correct_action']][0]
    
    success = bool(reward > 0)
    
    response = {
        'observation': observation,
        'action_taken': action_name,
        'action_taken_id': action,
        'expected_action': correct_action_name,
        'expected_action_id': info['correct_action'],
        'reward': reward,
        'feedback': info['msg'],
        'success': success
    }
    
    # Log to DB
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        INSERT INTO logs (timestamp, difficulty, attack_type, agent_action, expected_action, reward, success, payload)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (datetime.now().isoformat(), difficulty, observation.get('type', 'unknown'), action_name, correct_action_name, reward, success, json.dumps(observation)))
    conn.commit()
    conn.close()
    
    return jsonify(response)

@app.route('/api/admin/logs', methods=['GET'])
def get_logs():
    limit = request.args.get('limit', 100)
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute('SELECT * FROM logs ORDER BY id DESC LIMIT ?', (limit,))
    rows = c.fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])

@app.route('/api/admin/config', methods=['GET', 'POST'])
def admin_config():
    if request.method == 'POST':
        data = request.json or {}
        if 'is_active' in data:
            agent.is_active = bool(data['is_active'])
            
        forced = data.get('forced_scenario')
        if forced == 'random':
            forced = None
            
        for env in environments.values():
            env.forced_scenario = forced
            
        return jsonify({"status": "success"})
    
    return jsonify({
        "is_active": getattr(agent, 'is_active', True),
        "forced_scenario": getattr(environments['beginner'], 'forced_scenario', None) or 'random'
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
