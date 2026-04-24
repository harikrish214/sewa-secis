from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.env.crisis_env import CrisisEnv
from backend.agent.llm_agent import LLMAgent
from backend.evaluation.replay import save_episode
import json, os

app = FastAPI()

DEFAULT_ORIGINS = [
    "http://localhost:8080", "http://127.0.0.1:8080",
    "http://localhost:8081", "http://127.0.0.1:8081",
    "http://localhost:8082", "http://127.0.0.1:8082",
    "http://localhost:8000", "http://127.0.0.1:8000",
    "https://sawa-secis-dashboard--bhuvanmh2007.replit.app",
]

raw_origins = os.getenv("CORS_ALLOW_ORIGINS")
allowed_origins = (
    [origin.strip() for origin in raw_origins.split(",") if origin.strip()]
    if raw_origins
    else DEFAULT_ORIGINS
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

env = CrisisEnv()
agent = LLMAgent()

LOG = "logs/rewards.json"

def log(data):
    if not os.path.exists("logs"):
        os.makedirs("logs")
    
    if not os.path.exists(LOG):
        with open(LOG, "w") as f:
            json.dump([], f)

    with open(LOG, "r+") as f:
        try:
            logs = json.load(f)
        except json.JSONDecodeError:
            logs = []
        logs.append(data)
        f.seek(0)
        json.dump(logs, f, indent=2)

@app.get("/reset")
def reset():
    return {"state": env.reset()}

@app.get("/step")
def step():
    state = env.state
    action = agent.act(state)

    new_state, reward, done, meta = env.step(action)

    agent.memory.store(state, action, reward)

    response = {
        "state": new_state,
        "action": action,
        "reward": reward,
        "meta": meta,
        "done": done,
        "reflection": agent.reflect()
    }

    log(response)

    if done:
        save_episode(env.history, path="logs/episodes.json")

    return response
