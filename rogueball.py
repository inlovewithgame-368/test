import curses
import random
import time
import argparse

GRAVITY = 0.5
FRICTION = 0.9
IMPULSE = 2.0
FRAME_TIME = 0.05  # 20 FPS

class BallGame:
    def __init__(self, stdscr, width=60, height=20, max_frames=None):
        self.stdscr = stdscr
        self.width = width
        self.height = height
        self.ball_x = width // 2
        self.ball_y = 1
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.health = 3
        self.frames = 0
        self.max_frames = max_frames
        self.level = 1
        self.generate_level()

    def generate_level(self):
        random.seed()
        self.obstacles = set()
        for _ in range(self.level + 2):
            ox = random.randint(2, self.width - 2)
            oy = random.randint(2, self.height - 2)
            self.obstacles.add((ox, oy))
        self.goal = (random.randint(1, self.width - 2), random.randint(1, self.height - 2))

    def handle_input(self):
        if not self.stdscr:
            return True
        self.stdscr.nodelay(True)
        try:
            key = self.stdscr.getch()
        except curses.error:
            key = -1
        if key == curses.KEY_LEFT:
            self.vel_x -= IMPULSE
        elif key == curses.KEY_RIGHT:
            self.vel_x += IMPULSE
        elif key == curses.KEY_UP:
            self.vel_y -= IMPULSE
        elif key in (ord('q'), ord('Q')):
            return False
        return True

    def update_physics(self):
        self.vel_y += GRAVITY
        self.ball_x += self.vel_x
        self.ball_y += self.vel_y
        if self.ball_x < 1:
            self.ball_x = 1
            self.vel_x = -self.vel_x * FRICTION
        elif self.ball_x > self.width - 2:
            self.ball_x = self.width - 2
            self.vel_x = -self.vel_x * FRICTION
        if self.ball_y < 1:
            self.ball_y = 1
            self.vel_y = -self.vel_y * FRICTION
        elif self.ball_y > self.height - 2:
            self.ball_y = self.height - 2
            self.vel_y = -self.vel_y * FRICTION
        pos = (round(self.ball_x), round(self.ball_y))
        if pos in self.obstacles:
            self.health -= 1
            self.vel_x = -self.vel_x * FRICTION
            self.vel_y = -self.vel_y * FRICTION
            if self.health <= 0:
                self.reset_game()
        if pos == self.goal:
            self.level += 1
            self.ball_x = self.width // 2
            self.ball_y = 1
            self.vel_x = self.vel_y = 0
            self.generate_level()

    def reset_game(self):
        self.level = 1
        self.health = 3
        self.ball_x = self.width // 2
        self.ball_y = 1
        self.vel_x = self.vel_y = 0
        self.generate_level()

    def draw(self):
        if not self.stdscr:
            return
        self.stdscr.clear()
        for x in range(self.width):
            self.stdscr.addch(0, x, '#')
            self.stdscr.addch(self.height - 1, x, '#')
        for y in range(self.height):
            self.stdscr.addch(y, 0, '#')
            self.stdscr.addch(y, self.width - 1, '#')
        for (ox, oy) in self.obstacles:
            if 0 < oy < self.height-1 and 0 < ox < self.width-1:
                self.stdscr.addch(oy, ox, 'X')
        gx, gy = self.goal
        self.stdscr.addch(gy, gx, '*')
        self.stdscr.addch(round(self.ball_y), round(self.ball_x), 'O')
        self.stdscr.addstr(self.height, 0, f"HP:{self.health} Level:{self.level}")
        self.stdscr.refresh()

    def loop(self):
        while True:
            cont = self.handle_input()
            if not cont:
                break
            self.update_physics()
            self.draw()
            self.frames += 1
            if self.max_frames and self.frames >= self.max_frames:
                break
            time.sleep(FRAME_TIME)

    def simulate(self):
        while True:
            self.update_physics()
            self.frames += 1
            if self.max_frames and self.frames >= self.max_frames:
                break
            time.sleep(FRAME_TIME)


def main(max_frames=None, headless=False):
    if headless:
        game = BallGame(None, max_frames=max_frames)
        game.simulate()
    else:
        def wrapped(stdscr):
            curses.curs_set(0)
            game = BallGame(stdscr, max_frames=max_frames)
            game.loop()
            return game
        game = curses.wrapper(wrapped)
    print(f"Test run complete: frames={game.frames}, position=({round(game.ball_x)}, {round(game.ball_y)})")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Roguelike bouncing ball game")
    parser.add_argument('--frames', type=int, default=None, help='Max frames to run (for testing)')
    parser.add_argument('--headless', action='store_true', help='Run without curses (for automated tests)')
    args = parser.parse_args()
    main(max_frames=args.frames, headless=args.headless)
