import random
import copy

class CrisisEnv:
    def __init__(self):
        self.max_steps = 60
        self.max_ambulances = 3
        self.reset()

    def reset(self):
        self.step_count = 0
        self.resolved_total = 0
        self.last_targets = []

        self.state = {
            "incidents": self._gen_incidents(5),
            "resources": {"ambulances": self.max_ambulances},
            "system_state": {
                "hospital_capacity": 6,
                "traffic_level": random.uniform(0.2, 0.8)
            },
            "ambulances": self._init_ambulances(),
            "drift_flag": False
        }

        self.history = []

        return copy.deepcopy(self.state)

    def _gen_incidents(self, n):
        return [{
            "id": random.randint(1000, 9999),
            "severity": round(random.uniform(0.3, 1.0), 2),
            "x": random.random(),
            "y": random.random()
        } for _ in range(n)]

    def _init_ambulances(self):
        return [
            {"id": i, "x": random.random(), "y": random.random(), "status": "idle"}
            for i in range(self.max_ambulances)
        ]

    def _key(self):
        return "incidents" if "incidents" in self.state else "incident_list"

    # ---------------- ACTION ----------------
    def apply_action(self, action):
        penalty = 0
        resolved_now = 0

        key = self._key()
        incidents = self.state[key]

        target = action.get("target")

        match = next((i for i in incidents if i["id"] == target), None)

        if match and self.state["resources"]["ambulances"] > 0:
            incidents.remove(match)
            self.state["resources"]["ambulances"] -= 1
            resolved_now += 1
            self.resolved_total += 1
        else:
            penalty += 5

        # repeated action penalty
        if target in self.last_targets:
            penalty += 2

        self.last_targets.append(target)
        if len(self.last_targets) > 3:
            self.last_targets.pop(0)

        return penalty, resolved_now

    # ---------------- CASCADE ----------------
    def cascade(self):
        for inc in self.state[self._key()]:
            inc["severity"] = min(1.0, inc["severity"] + 0.1)

    # ---------------- DRIFT ----------------
    def drift(self):
        if random.random() < 0.3:
            if "incidents" in self.state:
                self.state["incident_list"] = self.state.pop("incidents")
            else:
                self.state["incidents"] = self.state.pop("incident_list")
            self.state["drift_flag"] = True
        else:
            self.state["drift_flag"] = False

    # ---------------- ADVERSARIAL ----------------
    def adversarial(self, ignored):
        if ignored > 2:
            self.state["system_state"]["traffic_level"] = min(
                1.0, self.state["system_state"]["traffic_level"] + 0.1
            )

            self.state[self._key()].append({
                "id": random.randint(1000, 9999),
                "severity": random.uniform(0.7, 1.0),
                "x": random.random(),
                "y": random.random()
            })

    # ---------------- REWARD ----------------
    def reward(self, resolved, penalty):
        inc = self.state[self._key()]

        ignored = sum(1 for i in inc if i["severity"] > 0.7)
        overflow = max(0, len(inc) - self.state["system_state"]["hospital_capacity"])

        response_time = self.state["system_state"]["traffic_level"] * 10
        idle = self.state["resources"]["ambulances"]

        reward = (
            10 * resolved
            - 0.5 * response_time
            - 2 * idle
            - 3 * ignored
            - 3 * overflow
            - penalty
        )

        return reward, {
            "resolved": resolved,
            "ignored": ignored,
            "overflow": overflow,
            "idle": idle,
            "penalty": penalty
        }

    # ---------------- STEP ----------------
    def step(self, action):
        self.step_count += 1

        penalty, resolved = self.apply_action(action)
        self.cascade()
        self.drift()

        reward, breakdown = self.reward(resolved, penalty)
        self.adversarial(breakdown["ignored"])

        # recycle ambulances
        self.state["resources"]["ambulances"] = min(
            self.max_ambulances,
            self.state["resources"]["ambulances"] + 1
        )

        done = self.step_count >= self.max_steps

        snapshot = {
            "state": copy.deepcopy(self.state),
            "action": action,
            "reward": reward
        }

        self.history.append(snapshot)

        return self.state, reward, done, {
            "reward_breakdown": breakdown,
            "drift_flag": self.state["drift_flag"]
        }
