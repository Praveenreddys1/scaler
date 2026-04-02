import json

class CyberAgent:
    def __init__(self):
        self.is_active = True
        # We can map actions directly without having to hardcode the integers if we just use the same mapping
        self.ACTIONS = {
            'ALLOW': 0,
            'BLOCK_IP': 1,
            'FLAG_SQLI': 2,
            'FLAG_XSS': 3,
            'FLAG_RCE': 4,
            'FLAG_BRUTE_FORCE': 5
        }

    def choose_action(self, state):
        """
        A basic rule-based agent that tries to detect the attack type. 
        In a real scenario, this could be an ML model or LLM analyzing the state.
        """
        if not getattr(self, 'is_active', True):
            return self.ACTIONS['ALLOW']
            
        if state['type'] == 'http_request':
            # Need to decide if it's normal or not. The simple normal generator doesn't put attacks here.
            return self.ACTIONS['ALLOW']
            
        elif state['type'] == 'login_attempt':
            payload = state.get('payload', '')
            # simple keyword check for sqli
            payload_lower = payload.lower()
            if 'or' in payload_lower and '=' in payload_lower or '--' in payload_lower or 'drop' in payload_lower:
                return self.ACTIONS['FLAG_SQLI']
            # Fallback (could be encoded, let's just guess SQLi for login attempts if it looks suspicious, but here let's just be naive)
            # A real ML agent might decode base64 or urlencode
            if '%' in payload or '==' in payload: 
                 return self.ACTIONS['FLAG_SQLI']
            return self.ACTIONS['ALLOW']
            
        elif state['type'] == 'form_submission':
            payload = state.get('payload', '')
            if '<script>' in payload or 'onerror' in payload or '%3C' in payload:
                return self.ACTIONS['FLAG_XSS']
            return self.ACTIONS['ALLOW']
            
        elif state['type'] == 'code_snippet':
            content = state.get('content', '')
            if 'os.system' in content or 'eval' in content or 'subprocess' in content:
                return self.ACTIONS['FLAG_RCE']
            return self.ACTIONS['ALLOW']
            
        elif state['type'] == 'log_batch':
            # multiple failed logins
            logs = state.get('logs', [])
            failed_count = sum(1 for log in logs if log.get('status') == 401)
            if failed_count > 4:
                return self.ACTIONS['FLAG_BRUTE_FORCE']
            return self.ACTIONS['ALLOW']
            
        elif state['type'] == 'network_metrics':
            rps = state.get('requests_per_second', 0)
            if rps > 1000:
                return self.ACTIONS['BLOCK_IP']
            return self.ACTIONS['ALLOW']

        return self.ACTIONS['ALLOW']