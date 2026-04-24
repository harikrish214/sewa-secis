from env.crisis_env import CrisisEnv
from agent.llm_agent import LLMAgent

env = CrisisEnv()
agent = LLMAgent()

state = env.reset()

total_reward = 0

print("--- Starting Test Run (30 steps) ---")
for i in range(30):
    action = agent.act(state)
    state, reward, done, meta = env.step(action)

    total_reward += reward

    print(f"Step {i+1}: Reward: {reward:.2f} | Drift: {meta['drift_flag']} | Incidents: {len(state.get('incidents', state.get('incident_list', [])))}")

    if done:
        print("Episode finished early.")
        break

print(f"--- Test Run Complete ---")
print(f"Total Reward: {total_reward:.2f}")
print(f"Reflection: {agent.reflect()}")
