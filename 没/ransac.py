import open3d as o3d
import numpy as np

# 点群読み込み
pcd = o3d.io.read_point_cloud("tengun/100.ply")

if len(pcd.points) == 0:
    raise ValueError("点群が空です。ファイル名やフォーマットを確認してください。")


# RANSACで平面を検出（床を想定）
plane_model, inliers = pcd.segment_plane(
    distance_threshold=0.00001,  # 平面からの距離しきい値
    ransac_n=3,
    num_iterations=1000
)
[a, b, c, d] = plane_model
print(f"平面モデル: {plane_model}")

# 床の点（inliers）を除外
pcd_no_floor = pcd.select_by_index(inliers, invert=True)

# 結果を保存
o3d.io.write_point_cloud("tengun/100Ran.ply", pcd_no_floor)

# 可視化
o3d.visualization.draw_geometries([pcd_no_floor])
