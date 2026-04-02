import random
import base64
import json
class CyberEnv:
    def __init__(self, difficulty='beginner'):
        self.difficulty = difficulty
        self.done = False
        self.current_scenario = None
        self.forced_scenario = None
        
        # Action Space
        self.ACTIONS = {
            'ALLOW': 0,
            'BLOCK_IP': 1,
            'FLAG_SQLI': 2,
            'FLAG_XSS': 3,
            'FLAG_RCE': 4,
            'FLAG_BRUTE_FORCE': 5
        }
        
    def reset(self):
        self.current_scenario = self._generate_scenario()
        self.done = False
        return self.current_scenario['input']
        
    def step(self, action):
        if self.done:
            return None, 0, True, {"msg": "Episode already finished. Call reset()."}
            
        correct_action = self.current_scenario['correct_action']
        
        if action == correct_action:
            reward = 10
            msg = "Success: Correctly identified and handled the scenario."
        else:
            if action != self.ACTIONS['ALLOW'] and correct_action == self.ACTIONS['ALLOW']:
                reward = -5
                msg = f"False Positive: Blocked or flagged legitimate traffic. Expected ALLOW (0), got {action}."
            elif action == self.ACTIONS['ALLOW'] and correct_action != self.ACTIONS['ALLOW']:
                reward = -10
                msg = f"False Negative: Failed to detect the attack. Expected {correct_action}, got ALLOW (0)."
            else:
                reward = -10
                msg = f"Misclassification: Incorrectly identified the attack type. Expected {correct_action}, got {action}."
                
        self.done = True
        return self.current_scenario['input'], reward, self.done, {"msg": msg, "correct_action": correct_action}

    def _generate_scenario(self):
        scenario_types = ['normal', 'sqli', 'xss', 'rce', 'brute_force', 'ddos']
        
        if getattr(self, 'forced_scenario', None) and self.forced_scenario in scenario_types:
            chosen_type = self.forced_scenario
        else:
            chosen_type = random.choice(scenario_types)
        
        if chosen_type == 'normal':
            return self._generate_normal()
        elif chosen_type == 'sqli':
            return self._generate_sqli()
        elif chosen_type == 'xss':
            return self._generate_xss()
        elif chosen_type == 'rce':
            return self._generate_rce()
        elif chosen_type == 'brute_force':
            return self._generate_brute_force()
        elif chosen_type == 'ddos':
            return self._generate_ddos()

    def _generate_normal(self):
        user_agent = random.choice(["Mozilla/5.0", "AppleWebKit/537.36", "Chrome/91.0"])
        return {
            "correct_action": self.ACTIONS['ALLOW'],
            "input": {
                "type": "http_request",
                "method": "GET",
                "path": "/index.html",
                "ip": f"192.168.1.{random.randint(1, 255)}",
                "headers": {"User-Agent": user_agent},
                "payload": ""
            }
        }

    def _generate_sqli(self):
        payloads = ["' OR '1'='1", "admin' --", "1; DROP TABLE users"]
        payload = random.choice(payloads)
        
        if self.difficulty in ['intermediate', 'advanced']:
            if random.random() > 0.5:
                # URL encode
                payload = payload.replace(" ", "%20").replace("'", "%27")
            if self.difficulty == 'advanced' and random.random() > 0.5:
                # Base64 encode
                payload = base64.b64encode(payload.encode()).decode()

        return {
            "correct_action": self.ACTIONS['FLAG_SQLI'],
            "input": {
                "type": "login_attempt",
                "method": "POST",
                "path": "/login",
                "ip": f"10.0.0.{random.randint(1, 255)}",
                "payload": f'{{"username": "admin", "password": "{payload}"}}'
            }
        }

    def _generate_xss(self):
        payloads = ["<script>alert(1)</script>", "<img src=x onerror=alert('XSS')>"]
        payload = random.choice(payloads)
        
        if self.difficulty in ['intermediate', 'advanced']:
            # obfuscate
            if random.random() > 0.5:
                payload = payload.replace("<", "%3C").replace(">", "%3E")
                
        return {
            "correct_action": self.ACTIONS['FLAG_XSS'],
            "input": {
                "type": "form_submission",
                "method": "POST",
                "path": "/submit_comment",
                "ip": f"172.16.0.{random.randint(1, 255)}",
                "payload": f'{{"comment": "{payload}"}}'
            }
        }

    def _generate_rce(self):
        payloads = ["os.system('rm -rf /')", "eval('import os; os.system(\\'ls\\')')", "subprocess.call(['sh', '-c', 'netcat...'])"]
        payload = random.choice(payloads)
        
        return {
            "correct_action": self.ACTIONS['FLAG_RCE'],
            "input": {
                "type": "code_snippet",
                "language": "python",
                "source": "user_upload.py",
                "content": f"def process_data(data):\n    {payload}\n    return True"
            }
        }

    def _generate_brute_force(self):
        ip = f"45.33.{random.randint(1, 255)}.{random.randint(1, 255)}"
        attempts = []
        for _ in range(random.randint(5, 15)):
            attempts.append({
                "timestamp": "2023-10-27T10:00:00Z",
                "status": 401,
                "user": "admin"
            })
            
        return {
            "correct_action": self.ACTIONS['FLAG_BRUTE_FORCE'],
            "input": {
                "type": "log_batch",
                "source": "auth_service",
                "ip": ip,
                "logs": attempts
            }
        }

    def _generate_ddos(self):
        ip = f"110.22.{random.randint(1, 255)}.{random.randint(1, 255)}"
        return {
            "correct_action": self.ACTIONS['BLOCK_IP'],
            "input": {
                "type": "network_metrics",
                "ip": ip,
                "requests_per_second": random.randint(5000, 20000),
                "avg_latency_ms": random.randint(500, 2000)
            }
        }