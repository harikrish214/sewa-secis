import copy

def evaluate(env, state, action):
    env_copy = copy.deepcopy(env)
    env_copy.state = copy.deepcopy(state)

    _, reward, _, _ = env_copy.step(action)
    return reward
