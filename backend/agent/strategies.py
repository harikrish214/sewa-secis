def greedy(state):
    key = "incidents" if "incidents" in state else "incident_list"
    inc = state[key]
    if not inc:
        return -1
    return max(inc, key=lambda x: x["severity"])["id"]

def conservative(state):
    key = "incidents" if "incidents" in state else "incident_list"
    inc = state[key]
    if not inc:
        return -1
    return min(inc, key=lambda x: x["severity"])["id"]
