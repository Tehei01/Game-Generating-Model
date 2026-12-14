"""Tiny deterministic Pong. Run this file to play it (W/S or arrow keys)."""
import numpy as np

SIZE = 64
PADDLE_H = 12
STAY, UP, DOWN = 0, 1, 2


class Pong:
    def __init__(self):
        self.left_y = self.right_y = (SIZE - PADDLE_H) // 2
        self._serve()

    def _serve(self):
        # Always the same serve, so the model never has to guess.
        self.bx, self.by = SIZE // 2, SIZE // 2
        self.vx, self.vy = 2, 1

    def step(self, action):
        """Advance one frame. You control the RIGHT paddle."""
        top = SIZE - PADDLE_H
        if action == UP:
            self.right_y = max(0, self.right_y - 2)
        elif action == DOWN:
            self.right_y = min(top, self.right_y + 2)

        # Opponent is slower than a steep shot, so it can be beaten.
        centre = self.left_y + PADDLE_H // 2
        if self.by < centre:
            self.left_y = max(0, self.left_y - 1)
        elif self.by > centre:
            self.left_y = min(top, self.left_y + 1)

        self.bx += self.vx
        self.by += self.vy

        # Walls (the ball is 2x2)
        if self.by <= 0:
            self.by, self.vy = 0, abs(self.vy)
        elif self.by >= SIZE - 2:
            self.by, self.vy = SIZE - 2, -abs(self.vy)

        # Paddles sit at x=2..3 and x=60..61
        if self.vx < 0 and self.bx <= 4:
            self._bounce(self.left_y, 4)
        elif self.vx > 0 and self.bx >= 58:
            self._bounce(self.right_y, 58)

        if self.bx < 0 or self.bx > SIZE - 2:
            self._serve()

    def _bounce(self, paddle_y, face_x):
        if paddle_y - 1 <= self.by <= paddle_y + PADDLE_H - 1:
            offset = (self.by + 1) - (paddle_y + PADDLE_H // 2)
            self.vy = max(-2, min(2, round(offset / 3)))
            self.vx = -self.vx
            self.bx = face_x

    def render(self):
        f = np.zeros((SIZE, SIZE), dtype=np.uint8)
        f[self.left_y:self.left_y + PADDLE_H, 2:4] = 255
        f[self.right_y:self.right_y + PADDLE_H, 60:62] = 255
        f[self.by:self.by + 2, max(0, self.bx):max(0, self.bx + 2)] = 255
        return f


def main():
    import pygame
    pygame.init()
    screen = pygame.display.set_mode((512, 512))
    pygame.display.set_caption("Pong")
    clock, game = pygame.time.Clock(), Pong()
    while not any(e.type == pygame.QUIT for e in pygame.event.get()):
        k = pygame.key.get_pressed()
        action = UP if k[pygame.K_w] or k[pygame.K_UP] else \
                 DOWN if k[pygame.K_s] or k[pygame.K_DOWN] else STAY
        game.step(action)
        rgb = np.repeat(game.render().T[:, :, None], 3, axis=2)
        pygame.transform.scale(pygame.surfarray.make_surface(rgb), (512, 512), screen)
        pygame.display.flip()
        clock.tick(30)
    pygame.quit()


if __name__ == "__main__":
    main()
