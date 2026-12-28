<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0b1426,50:22314e,100:2496ed&height=220&section=header&text=ROS%202%20Using%20Docker&fontSize=60&fontColor=ffffff&fontAlignY=38&desc=A%20Containerized%20ROS%202%20Jazzy%20Workspace&descAlignY=60&descSize=18&animation=fadeIn" width="100%" alt="ROS 2 Using Docker banner"/>

<a href="https://github.com/AdyaaKhera/ros2-using-docker">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=20&pause=1000&color=2496ED&center=true&vCenter=true&width=640&lines=ROS+2+Jazzy+in+a+Docker+container;Python+publisher+and+subscriber+nodes;Packaged+and+built+with+colcon;Runs+in+the+cloud+with+GitHub+Codespaces" alt="Project capabilities" />
</a>

<br/>

![ROS 2](https://img.shields.io/badge/ROS_2-Jazzy-22314E?style=for-the-badge&logo=ros&logoColor=white)
![Docker](https://img.shields.io/badge/Container-Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Python](https://img.shields.io/badge/Nodes-Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Codespaces](https://img.shields.io/badge/Cloud-GitHub_Codespaces-181717?style=for-the-badge&logo=github&logoColor=white)

**[Overview](#overview)** · **[Robot Demo](#robot-demo)** · **[Architecture](#system-architecture)** · **[Setup](#installation-and-setup)** · **[Quick Reference](#quick-reference)** · **[Structure](#repository-structure)** · **[Troubleshooting](#troubleshooting)**

</div>

---

## Overview

> A containerized **ROS 2 Jazzy** workspace containing a small Python package, `my_robot`, in which one node publishes messages to a topic and another receives them. ROS 2 is installed only inside the Docker image, so the workspace can be run in GitHub Codespaces or on any machine with Docker.

<table>
<tr>
<td align="center" width="20%"><b>Reproducible image</b><br/><sub>The environment is defined by one <code>Dockerfile</code></sub></td>
<td align="center" width="20%"><b>Persistent code</b><br/><sub>The repository is mounted into the container at <code>/ws</code></sub></td>
<td align="center" width="20%"><b>Publisher node</b><br/><sub><code>counter</code> sends a running count on a timer</sub></td>
<td align="center" width="20%"><b>Subscriber node</b><br/><sub><code>listener</code> logs and counts each message received</sub></td>
<td align="center" width="20%"><b>No local install</b><br/><sub>Codespaces runs the entire workflow in the cloud</sub></td>
</tr>
</table>

---

## Robot Demo

A robot dog follows a flying drone, simulated in [MuJoCo](https://mujoco.org) and shown live in [Foxglove](https://foxglove.dev).

<div align="center">
<img src="docs/media/demo.gif" width="640" alt="A Unitree Go2 robot dog following a drone in a circle"/>
</div>

**1. Build and start the container**

```bash
docker build -t my-ros2 .
docker run -it --rm --name ros2 -p 127.0.0.1:8765:8765 -p 127.0.0.1:6080:6080 -v "$(pwd)":/ws my-ros2
```

**2. Start the simulation** (inside the container)

```bash
colcon build
source install/setup.bash
ros2 launch launch/mujoco.launch.py
```

**3. Open the interactive MuJoCo viewer.** Open `http://localhost:6080/vnc.html?autoconnect=true&resize=remote` in a browser. In GitHub Codespaces, open forwarded port **6080** from the **Ports** tab, keep its visibility **Private**, then add `/vnc.html?autoconnect=true&resize=remote` to its URL. The cloud view uses low-poly robot meshes and a 1024x640 desktop to reduce rendering work; physics still uses the full model. You can orbit, zoom, and inspect the live simulation in the MuJoCo window.

**4. Watch the camera stream.** In Foxglove, open a WebSocket connection to `ws://localhost:8765`, add an **Image** panel, and choose the topic `/camera/compressed`.

<div align="center">
<img src="docs/media/robots.png" width="480" alt="One frame from the simulated camera"/>
</div>

**5. Fly the drone in a circle** (in a second terminal)

```bash
docker exec -it ros2 bash
ros2 topic pub -r 5 /drone/cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.3}, angular: {z: 0.4}}"
```

Press `Ctrl+C` to stop. The drone then hovers in place.

---

## System Architecture

```mermaid
flowchart LR
    REPO[("Repository<br/>source code")]

    subgraph CONT["Docker container: ros2"]
        direction LR
        PUB["counter<br/>publisher"]
        TOPIC(["/chatter<br/>std_msgs/msg/String"])
        SUB["listener<br/>subscriber"]
        PUB --> TOPIC --> SUB
    end

    REPO <-->|"mounted at /ws"| CONT

    style CONT fill:#0b1426,stroke:#2496ed,color:#fff
```

| Program | Source File | Role | Behavior |
|:--|:--|:--|:--|
| `counter` | `counter.py` | Publisher | Increments a count and publishes it each time its timer fires |
| `listener` | `my_listener.py` | Subscriber | Logs each message with the total number received so far |

<sub>The two counts differ when the listener starts after the counter, because a subscriber receives only the messages published after it joins.</sub>

---

## Installation and Setup

### 1. Open the Repository

**GitHub Codespaces:** select **Code > Codespaces > Create codespace on main**. Docker is available in the default codespace.

**Local machine:** with Docker installed and running, clone the repository:

```bash
git clone https://github.com/AdyaaKhera/ros2-using-docker.git
cd ros2-using-docker
```

### 2. Build the Image and Start the Container

```bash
docker build -t my-ros2 .
docker run -it --rm --name ros2 -p 127.0.0.1:6080:6080 -v "$(pwd)":/ws my-ros2
```

### 3. Build the Package

Inside the container:

```bash
cd /ws
colcon build
source install/setup.bash
```

### 4. Run the Nodes

In the same terminal, start the publisher:

```bash
ros2 run my_robot counter
```

In a second terminal, enter the running container and start the subscriber:

```bash
docker exec -it ros2 bash
source /ws/install/setup.bash
ros2 run my_robot listener
```

The listener prints one line for each message it receives. Press `Ctrl+C` in either terminal to stop a node.

---

## Quick Reference

### Where to Run Commands

| Prompt | Location | Commands |
|:--|:--|:--|
| `@username ➜` | Codespace, outside the container | `docker`, `git` |
| `root@...:/ws#` | Inside the container | `ros2`, `colcon` |

### Docker

| Task | Command |
|:--|:--|
| Build the image | `docker build -t my-ros2 .` |
| Start the container | `docker run -it --rm --name ros2 -p 127.0.0.1:6080:6080 -v "$(pwd)":/ws my-ros2` |
| Open another terminal in it | `docker exec -it ros2 bash` |
| List running containers | `docker ps` |
| List images | `docker images` |
| Stop the container | `docker stop ros2` |
| Show disk usage | `docker system df` |
| Remove unused data | `docker system prune` |

| `docker run` Option | Meaning |
|:--|:--|
| `-it` | Opens an interactive terminal |
| `--rm` | Deletes the container on exit |
| `--name ros2` | Names the container |
| `-v "$(pwd)":/ws` | Shares the current folder with the container as `/ws` |

### ROS 2

| Task | Command |
|:--|:--|
| Build the workspace | `colcon build` |
| Load the built package | `source /ws/install/setup.bash` |
| Run a node | `ros2 run <package> <program>` |
| List a package's programs | `ros2 pkg executables my_robot` |
| List running nodes | `ros2 node list` |
| List active topics | `ros2 topic list` |
| Print messages on a topic | `ros2 topic echo /chatter` |
| Measure the publishing rate | `ros2 topic hz /chatter` |
| Show publishers and subscribers | `ros2 topic info /chatter` |
| Publish from the terminal | `ros2 topic pub /chatter std_msgs/msg/String "{data: hello}"` |

### Linux

| Task | Command |
|:--|:--|
| Show the current folder | `pwd` |
| List files with details | `ls -la` |
| Change folder | `cd <folder>` |
| Create a folder | `mkdir -p <folder>` |
| Copy, or move and rename | `cp <from> <to>`, `mv <from> <to>` |
| Delete a file permanently | `rm <file>` |
| Print a file | `cat <file>` |
| Search inside a file | `grep -n "text" <file>` |
| Find files by name | `find . -name "*.py"` |

### After Making a Change

| Change | Required Action |
|:--|:--|
| Python node or `setup.py` | Run `colcon build`, then restart the node |
| `Dockerfile` | Run `docker build` again, then start a new container |
| New container terminal | Run `source /ws/install/setup.bash` |

---

## Repository Structure

```text
ros2-using-docker/
├── Dockerfile                  # ROS 2 Jazzy image with MuJoCo and Foxglove
├── README.md
├── docs/media/                 # README image and GIF
├── launch/
│   └── mujoco.launch.py        # Starts the robot demo
├── tools/
│   └── simplify_meshes.py      # Makes lighter robot models for the camera
└── src/
    └── my_robot/
        ├── package.xml         # Package metadata and dependencies
        ├── setup.py            # Defines the counter and listener programs
        └── my_robot/
            ├── counter.py      # Publisher node
            ├── my_listener.py  # Subscriber node
            ├── mujoco_sim.py   # Robot physics
            ├── camera.py       # Draws the robots and sends the video
            └── follower.py     # Makes the dog follow the drone
```

<sub>Selected files are shown. <code>colcon build</code> also generates <code>build/</code>, <code>install/</code>, and <code>log/</code>, which should not be committed.</sub>

---

## Troubleshooting

| Symptom | Likely Cause | Resolution |
|:--|:--|:--|
| `ros2: command not found` | The command was run outside the container | Run `docker exec -it ros2 bash` first |
| `Package 'my_robot' not found` | The workspace is not built or not sourced | Run `colcon build`, then `source /ws/install/setup.bash` |
| `No executable found` | The program name is misspelled | Check `ros2 pkg executables my_robot` |
| `No such container: ros2` | The container is not running | Start it with the `docker run` command above |
| The listener prints nothing | The publisher is stopped, or the topic names differ | Check `ros2 topic info /chatter` |
| Code changes have no effect | The package was not rebuilt | Run `colcon build` and restart the node |
| Files cannot be edited in VS Code | They were created by `root` in the container | Run `sudo chown -R $(whoami) .` outside the container |
