def efficiency(total_reward, steps):
    return total_reward / steps if steps else 0

def success(resolved, total):
    return resolved / total if total else 0
