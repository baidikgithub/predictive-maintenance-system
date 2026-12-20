"""Send live sensor readings to the API, simulating real machines.

Start the API first, then run from backend/:
    python -m scripts.simulate_stream --interval 2 --degrade 2

Each tick, every machine sends one reading (one simulated hour). `--degrade N`
starts a failure pattern on N random machines so you can watch risk rise on the dashboard.
"""
import argparse
import time
from datetime import datetime

import httpx
import numpy as np

from ml.config import SENSOR_COLUMNS
from ml.synthetic import MachineSimulator


def make_simulator(client: httpx.Client, machine: dict, rng: np.random.Generator) -> MachineSimulator:
    """Continue from the machine's real history so the first live readings don't look like a sudden fault."""
    history = client.get(f"/sensors/readings/{machine['id']}", params={"limit": 168}).raise_for_status().json()
    baseline, start_hour = None, 0
    if history:
        # The median ignores the minority of readings taken during a degradation episode.
        baseline = {c: float(np.median([r[c] for r in history])) for c in SENSOR_COLUMNS}
        start_hour = datetime.fromisoformat(history[-1]["timestamp"]).hour + 1
    return MachineSimulator(machine["machine_type"], rng, failure_rate=1 / 200,
                            baseline=baseline, start_hour=start_hour)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api", default="http://localhost:8000/api/v1")
    parser.add_argument("--interval", type=float, default=3.0, help="seconds between ticks")
    parser.add_argument("--degrade", type=int, default=2, help="machines to start degrading immediately")
    parser.add_argument("--ticks", type=int, default=0, help="stop after N ticks (0 = run forever)")
    parser.add_argument("--api-key", default=None)
    args = parser.parse_args()

    headers = {"X-API-Key": args.api_key} if args.api_key else {}
    client = httpx.Client(base_url=args.api, headers=headers, timeout=10)
    machines = client.get("/machines").raise_for_status().json()
    if not machines:
        raise SystemExit("No machines found. Run `python -m scripts.seed_db` first.")

    rng = np.random.default_rng()
    sims = {m["id"]: make_simulator(client, m, rng) for m in machines}
    for mid in rng.choice(list(sims), size=min(args.degrade, len(sims)), replace=False):
        sims[int(mid)].start_degradation(duration=int(rng.integers(30, 50)))
    names = {m["id"]: m["name"] for m in machines}

    print(f"Streaming readings for {len(machines)} machines every {args.interval}s (Ctrl+C to stop)")
    tick = 0
    try:
        while args.ticks == 0 or tick < args.ticks:
            tick += 1
            line = []
            for mid, sim in sims.items():
                out = sim.step()
                if out is None:
                    line.append(f"{names[mid]}:repair")
                    continue
                values, _, _ = out
                resp = client.post("/sensors/readings", json={"machine_id": mid, **values})
                if resp.status_code >= 400:
                    line.append(f"{names[mid]}:ERR {resp.status_code}")
                    continue
                pred = resp.json().get("prediction")
                line.append(f"{names[mid]}:{pred['failure_probability']:.0%}" if pred else f"{names[mid]}:ok")
            print(f"[{tick:>4}] " + "  ".join(line))
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
