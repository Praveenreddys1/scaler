import json
from env import CyberEnv
from agent import CyberAgent

def main():
    print("Welcome to OpenEnv Cybersecurity Simulation!")
    
    agent = CyberAgent()
    
    difficulties = ['beginner', 'beginner', 'intermediate', 'advanced']
    
    for i, diff in enumerate(difficulties):
        print(f"\n--- Episode {i+1} : Difficulty = {diff.upper()} ---")
        
        env = CyberEnv(difficulty=diff)
        state = env.reset()
        
        print(f"Observation / Input:\n{json.dumps(state, indent=2)}")
        
        # Agent decides action
        action = agent.choose_action(state)
        
        # Reverse mapping for display
        action_name = [k for k, v in agent.ACTIONS.items() if v == action][0]
        print(f"\n[Agent Action] -> {action_name} ({action})")
        
        # Step the environment
        next_state, reward, done, info = env.step(action)
        
        # Display results
        correct_action_name = [k for k, v in agent.ACTIONS.items() if v == info['correct_action']][0]
        print(f"[Reward]       -> {reward}")
        print(f"[Feedback]     -> {info['msg']}")
        if action != info['correct_action']:
            print(f"[Expected]     -> {correct_action_name} ({info['correct_action']})")

if __name__ == "__main__":
    main()