# Roguelike Bouncing Ball

A terminal-based 2D roguelike featuring a physics-driven bouncing ball. Navigate the ball through randomly generated obstacles to reach the goal while managing limited health.

## Requirements

- Python 3 (uses only the standard library)

## How to Play

Run the game:

```
python rogueball.py
```

Controls:

- Arrow keys: push the ball
- q: quit

Each time you reach the `*` goal, a new level with more obstacles appears. Hitting `X` obstacles reduces health; lose all health to reset to level 1.

## Testing

To run a short automated test (runs a few frames and exits):

```
python rogueball.py --frames 5
```
