"""Record (frame, action) pairs from a bot that sometimes plays badly.

actions[i][t] is the key held while going from frames[i][t] to frames[i][t+1].
"""
import argparse
import numpy as np
from pong import Pong, PADDLE_H, SIZE, STAY, UP, DOWN


def bot(game, rng, state):
    # Occasionally hold a random key for a while, to cover odd positions.
    if state["hold"] > 0:
        state["hold"] -= 1
        return state["action"]
    if rng.random() < 0.03:
        state["hold"] = int(rng.integers(3, 20))
        state["action"] = int(rng.integers(3))
        return state["action"]
    # Otherwise aim a random part of the paddle at the ball (varies the angle).
    if rng.random() < 0.05:
        state["aim"] = int(rng.integers(-6, 7))
    target = game.by + 1 + state["aim"]
    centre = game.right_y + PADDLE_H // 2
    return UP if target < centre - 1 else DOWN if target > centre + 1 else STAY


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--episodes", type=int, default=200)
    p.add_argument("--length", type=int, default=600)
    p.add_argument("--out", default="pong_data.npz")
    p.add_argument("--seed", type=int, default=0)
    a = p.parse_args()

    rng = np.random.default_rng(a.seed)
    frames = np.zeros((a.episodes, a.length, SIZE, SIZE), dtype=np.uint8)
    actions = np.zeros((a.episodes, a.length), dtype=np.uint8)
    for i in range(a.episodes):
        game, state = Pong(), {"hold": 0, "action": STAY, "aim": 0}
        # Random start so episodes aren't copies of each other.
        game.right_y = int(rng.integers(0, SIZE - PADDLE_H + 1))
        game.left_y = int(rng.integers(0, SIZE - PADDLE_H + 1))
        game.by = int(rng.integers(2, SIZE - 4))
        game.vy = int(rng.integers(-2, 3))
        for t in range(a.length):
            frames[i, t] = game.render()
            actions[i, t] = bot(game, rng, state)
            game.step(actions[i, t])
    np.savez_compressed(a.out, frames=frames, actions=actions)
    print(f"Saved {a.episodes * a.length:,} frames to {a.out}")


if __name__ == "__main__":
    main()
