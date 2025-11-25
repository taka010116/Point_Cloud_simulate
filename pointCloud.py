import trimesh
import numpy as np
import os
from pathlib import Path

input_dir = "3D/"  # OBJ のフォルダ
output_dir = "kouho/"  # PLY 出力先
num_points = 10000
Path(output_dir).mkdir(parents=True, exist_ok=True)

def mesh_to_pointcloud(mesh_file, num_points=10000):
    mesh = trimesh.load(mesh_file)
    points, _ = trimesh.sample.sample_surface(mesh, num_points)
    return points

def save_pointcloud_ply(points, out_file):
    num_points = points.shape[0]
    with open(out_file, 'w') as f:
        f.write("ply\n")
        f.write("format ascii 1.0\n")
        f.write(f"element vertex {num_points}\n")
        f.write("property float x\n")
        f.write("property float y\n")
        f.write("property float z\n")
        f.write("end_header\n")
        for p in points:
            f.write(f"{p[0]} {p[1]} {p[2]}\n")

obj_files = [f for f in os.listdir(input_dir) if f.endswith(".obj")]

for obj_file in obj_files:
    obj_path = os.path.join(input_dir, obj_file)
    points = mesh_to_pointcloud(obj_path, num_points=num_points)
    base_name = os.path.splitext(obj_file)[0]
    out_file = os.path.join(output_dir, base_name + ".ply")
    save_pointcloud_ply(points, out_file)
    print(f"保存完了: {out_file}")

print("すべてのOBJを点群化してPLYとして保存しました。")
