import math

import numpy as np

LINK = 0.213      # thigh and shin length
SIDE = 0.0955     # sideways offset from hip to leg
HEIGHT = 0.27     # hip height while walking
PERIOD = 0.4      # seconds for one full step cycle
LIFT = 0.06       # how high a foot is raised

# Order: front left, front right, rear left, rear right
HIPS = np.array([[0.1934, 0.0465], [0.1934, -0.0465],
                 [-0.1934, 0.0465], [-0.1934, -0.0465]])
SIDES = np.array([SIDE, -SIDE, SIDE, -SIDE])
PHASES = np.array([0.0, 0.5, 0.5, 0.0])  # diagonal legs move together


def leg_angles(x, y, z, side):
    """Joint angles that put a foot at x, y, z, measured from its hip."""
    down = math.sqrt(max(y * y + z * z - side * side, 1e-4))
    hip = math.atan2(z, y) - math.atan2(-down, side)
    reach = min(math.hypot(x, down), 1.98 * LINK)
    knee = -math.acos(reach * reach / (2 * LINK * LINK) - 1)
    thigh = math.atan2(-x, down) - knee / 2
    return math.remainder(hip, 2 * math.pi), thigh, knee


class Gait:
    def __init__(self):
        self.time = 0.0
        self.command = np.zeros(3)  # smoothed forward, sideways, turn
        self.extra = np.zeros(3)  # added when it moves too slowly

    def step(self, wanted, velocity, roll, pitch, dt):
        """Return 12 joint angles for the wanted forward, sideways, turn."""
        wanted = np.clip(wanted, [-0.4, -0.3, -1.0], [0.8, 0.3, 1.0])
        self.command += np.clip(wanted - self.command, -1.5 * dt, 1.5 * dt)
        walking = np.abs(self.command).max() > 0.02
        self.time = self.time + dt if walking else 0.0
        if walking:
            self.extra += 1.0 * (self.command - velocity) * dt
            self.extra = np.clip(self.extra, -0.5, 0.5)
        else:
            self.extra[:] = 0
        push = self.command + self.extra

        angles = []
        for hip, side, offset in zip(HIPS, SIDES, PHASES):
            home = np.array([hip[0], hip[1] + side])
            turn = push[2] * np.array([-home[1], home[0]])
            stride = (push[:2] + turn) * PERIOD / 2
            foot, lift = np.zeros(2), 0.0
            if walking:
                phase = (self.time / PERIOD + offset) % 1.0
                if phase < 0.5:  # on the ground, pushing backward
                    foot = stride * (0.5 - 2 * phase)
                else:  # in the air, swinging forward
                    swing = 2 * phase - 1
                    foot = stride * (-0.5 * math.cos(math.pi * swing))
                    lift = LIFT * math.sin(math.pi * swing)
            level = 0.5 * (roll * home[1] - pitch * home[0])
            angles += leg_angles(foot[0], side + foot[1],
                                 -HEIGHT + lift + level, side)
        return np.array(angles)
