import math

import mujoco
import numpy as np
from my_robot.gait import Gait

MODELS = "/opt/menagerie"
MODELS_LITE = "/opt/menagerie_lite"
STAND = np.tile([0.0, 0.9, -1.8], 4)  # hip, thigh, knee for each leg


class World:
    def __init__(self, models=MODELS):
        spec = mujoco.MjSpec()
        spec.option.timestep = 0.002
        spec.option.cone = mujoco.mjtCone.mjCONE_ELLIPTIC
        spec.option.impratio = 100
        spec.option.density = 1.225  # air
        spec.option.viscosity = 1.8e-5
        spec.visual.quality.shadowsize = 512
        spec.visual.quality.offsamples = 0
        spec.worldbody.add_light(pos=[0, 0, 5], dir=[0, 0, -1])
        spec.worldbody.add_geom(type=mujoco.mjtGeom.mjGEOM_PLANE,
                                size=[10, 10, 0.1], rgba=[0.3, 0.4, 0.5, 1])

        robots = [("quadruped", "unitree_go2/go2.xml", [0, 0, 0]),
                  ("drone", "skydio_x2/x2.xml", [1, 0, 0])]
        for name, path, pos in robots:
            robot = mujoco.MjSpec.from_file(f"{models}/{path}")
            robot.option.timestep = spec.option.timestep
            for key in list(robot.keys):
                robot.delete(key)
            frame = spec.worldbody.add_frame(pos=pos)
            spec.attach(robot, prefix=f"{name}/", frame=frame)

        self.model = spec.compile()
        self.data = mujoco.MjData(self.model)
        self.data.qpos[2] = 0.27
        self.data.qpos[7:19] = STAND
        mujoco.mj_forward(self.model, self.data)
        self.weight = 9.81 * self.model.body("drone/x2").subtreemass[0]
        self.goal = np.array([1.0, 0.0, 1.0])  # where the drone should hover
        self.goal_yaw = 0.0
        self.velocity = np.zeros(4)  # drone command: x, y, z, turn
        self.walk_command = np.zeros(3)
        self.gait = Gait()

    def step(self):
        self.walk()
        self.fly()
        mujoco.mj_step(self.model, self.data)


    def fly(self):
        dt = self.model.opt.timestep
        vx, vy, vz, turn = self.velocity
        self.goal_yaw += turn * dt
        c, s = math.cos(self.goal_yaw), math.sin(self.goal_yaw)
        speed = np.array([c * vx - s * vy, s * vx + c * vy, vz])
        self.goal += speed * dt
        self.goal[2] = max(0.2, self.goal[2])

        pos, (w, x, y, z) = self.data.qpos[19:22], self.data.qpos[22:26]
        vel, spin = self.data.qvel[18:21], self.data.qvel[21:24]
        roll = math.atan2(2 * (w * x + y * z), 1 - 2 * (x * x + y * y))
        pitch = math.asin(np.clip(2 * (w * y - z * x), -1, 1))
        yaw = math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))

        # Position error -> acceleration -> lean angles and total thrust
        ax, ay, az = np.clip(4 * (self.goal - pos) + 3 * (speed - vel), -3, 3)
        c, s = math.cos(yaw), math.sin(yaw)
        want_pitch = (c * ax + s * ay) / 9.81
        want_roll = (s * ax - c * ay) / 9.81
        thrust = self.weight * (1 + az / 9.81) / (math.cos(roll) * math.cos(pitch))

        # Lean error -> torques -> the four propellers
        turn_error = math.remainder(self.goal_yaw - yaw, 2 * math.pi)
        tx = 3.0 * (want_roll - roll) - 0.6 * spin[0]
        ty = 2.0 * (want_pitch - pitch) - 0.4 * spin[1]
        tz = 0.3 * turn_error + 0.2 * (turn - spin[2])
        a, b, d = tx / 0.72, ty / 0.56, tz / 0.0804
        base = thrust / 4
        self.data.ctrl[12:16] = np.clip([
            base - a + b - d, base + a + b + d,
            base + a - b - d, base - a - b + d], 0, 13)

    def walk(self):
        w, x, y, z = self.data.qpos[3:7]
        roll = math.atan2(2 * (w * x + y * z), 1 - 2 * (x * x + y * y))
        pitch = math.asin(np.clip(2 * (w * y - z * x), -1, 1))
        yaw = math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z))
        c, s = math.cos(yaw), math.sin(yaw)
        vx, vy, turn = self.data.qvel[[0, 1, 5]]
        velocity = np.array([c * vx + s * vy, -s * vx + c * vy, turn])

        target = self.gait.step(self.walk_command, velocity, roll, pitch,
                                self.model.opt.timestep)
        angles, speeds = self.data.qpos[7:19], self.data.qvel[6:18]
        self.data.ctrl[0:12] = 100 * (target - angles) - 2 * speeds
