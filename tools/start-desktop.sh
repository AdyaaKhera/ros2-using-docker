#!/usr/bin/env bash
set -e

export DISPLAY=:0
Xvfb "$DISPLAY" -screen 0 1024x640x24 -nolisten tcp &
for attempt in {1..50}; do
    if xdpyinfo -display "$DISPLAY" >/dev/null 2>&1; then
        break
    fi
    sleep 0.1
done
xdpyinfo -display "$DISPLAY" >/dev/null
openbox &
x11vnc -display "$DISPLAY" -forever -shared -localhost -nopw &
websockify --web=/usr/share/novnc/ 6080 localhost:5900 &
for attempt in {1..50}; do
    if python3 -c 'import socket; socket.create_connection(("127.0.0.1", 6080), timeout=1).close()' >/dev/null 2>&1; then
        break
    fi
    sleep 0.1
done
python3 -c 'import socket; socket.create_connection(("127.0.0.1", 6080), timeout=1).close()'

exec /ros_entrypoint.sh "$@"
