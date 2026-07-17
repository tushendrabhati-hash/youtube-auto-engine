import random

from state_store import load_json, save_json

LEARNING_DB = "learning.json"


def load_db():
    return load_json(LEARNING_DB, [])


def save_db(data):
    save_json(LEARNING_DB, data)


def simulate_stats():
    """
    (Real API later — abhi safe simulation)
    """
    return {
        "views": random.randint(100, 10000),
        "likes": random.randint(10, 1000),
        "watch_time": random.randint(20, 100)
    }


def score(stats):
    return (
        stats["views"] * 0.5
        + stats["likes"] * 2
        + stats["watch_time"] * 3
    )


def main():

    db = load_db()

    stats = simulate_stats()
    performance = score(stats)

    record = {
        "stats": stats,
        "score": performance
    }

    db.append(record)
    db = db[-30:]  # keep last 30 uploads

    save_db(db)

    print("Learning updated:", performance)


if __name__ == "__main__":
    main()
