import json

def save_episode(history, path="backend/logs/episodes.json"):
    try:
        with open(path, "r") as f:
            data = json.load(f)
    except:
        data = []

    data.append(history)

    with open(path, "w") as f:
        json.dump(data, f, indent=2)
