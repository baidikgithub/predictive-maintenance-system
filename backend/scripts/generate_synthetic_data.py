"""Generate a synthetic training dataset.

Run from backend/: python -m scripts.generate_synthetic_data --machines 40 --hours 2000
"""
import argparse
from pathlib import Path

from ml.config import RAW_DATA_PATH
from ml.synthetic import generate_dataset


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--machines", type=int, default=40)
    parser.add_argument("--hours", type=int, default=2000, help="hours of readings per machine")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", default=str(RAW_DATA_PATH))
    args = parser.parse_args()

    df = generate_dataset(args.machines, args.hours, args.seed)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print(f"Wrote {len(df):,} readings for {args.machines} machines to {out}")
    print("Label counts:", df["failure_type"].value_counts().to_dict())


if __name__ == "__main__":
    main()
