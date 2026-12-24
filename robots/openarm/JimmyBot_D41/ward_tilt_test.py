"""Run once while stopped. Observe only. No commands to wheels or arms."""
import builtins
import csv
import math
from datetime import datetime
from pathlib import Path

import omni.physx
import omni.timeline
import omni.usd
from isaacsim.core.simulation_manager import SimulationManager
from pxr import PhysxSchema, Sdf, Usd, UsdShade

CHASSIS = "/World/AGV_configured_v66/TZAGV_B02_vendor_v4/TZAGV_B02_root"
BODIES=[CHASSIS+"/"+k for k in ("base_link","slide_mount","openarm_left_link0","openarm_right_link0","openarm_left_hand","openarm_right_hand")]
FIELDS = ["sim_elapsed_s", "dt_s", "base_x_m", "base_y_m", "base_z_m",
          "roll_deg", "pitch_deg", "front_yaw_deg", "base_speed_xy_m_s",
          "head_forward_mm", "head_left_mm", "head_height_mm",
          "left_lift_height_mm", "right_lift_height_mm", "tilt_500mm_forward_mm",
          "tilt_500mm_left_mm", "tilt_1500mm_forward_mm", "tilt_1500mm_left_mm"]
for side in ("left", "right"):
    FIELDS.extend([f"{side}_palm_body_forward_mm", f"{side}_palm_body_left_mm",
                   f"{side}_palm_body_up_mm", f"{side}_palm_world_z_mm"])


def measure(poses):
    # Physics tensors use xyzw. Logical front is the chassis local -X.
    base, head, left, right = poses[:4]
    x, y, z, qx, qy, qz, qw = base
    yaw = math.atan2(-2*(qw*qz+qx*qy), -(1-2*(qy*qy+qz*qz)))
    pitch = math.asin(max(-1., min(1., 2*(qx*qz-qw*qy))))
    roll = math.atan2(-2*(qw*qx+qy*qz), 1-2*(qx*qx+qy*qy))
    dx, dy = head[0]-x, head[1]-y
    front = 1000*(dx*math.cos(yaw)+dy*math.sin(yaw))
    lateral = 1000*(-dx*math.sin(yaw)+dy*math.cos(yaw))
    # Virtual vertical rod rigidly attached to the chassis, yaw removed.
    a, b = math.sin(pitch)*math.cos(roll), -math.sin(roll)
    palms = []
    for palm in poses[4:]:
        # Transform world displacement through inverse yaw, pitch and roll.
        dx, dy, dz = (palm[i]-base[i] for i in range(3))
        u = dx*math.cos(yaw) + dy*math.sin(yaw)
        v = -dx*math.sin(yaw) + dy*math.cos(yaw)
        w = u*math.sin(pitch) + dz*math.cos(pitch)
        palms.extend([1000*(u*math.cos(pitch)-dz*math.sin(pitch)),
                      1000*(v*math.cos(roll)+w*math.sin(roll)),
                      1000*(-v*math.sin(roll)+w*math.cos(roll)), 1000*palm[2]])
    return [math.degrees(t) for t in (roll, pitch, yaw)] + [
        front, lateral, 1000*(head[2]-z), 1000*(left[2]-z), 1000*(right[2]-z),
        500*a, 500*b, 1500*a, 1500*b, *palms]


def vector(values):
    if hasattr(values, "detach"):
        values = values.detach().cpu().numpy()
    elif hasattr(values, "numpy"):
        values = values.numpy()
    return list(map(float, values[0]))


