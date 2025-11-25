import open3d as o3d
import numpy as np

# 点群読み込み
pcd = o3d.io.read_point_cloud("tengun/100.ply")

# 点群をnumpy配列に変換
points = np.asarray(pcd.points)

# --------------------------
# 歪み補正パラメータ
# --------------------------
fx, fy = 100, 100  # 仮の焦点距離 (MiDaSなどで使用される値に合わせる)
cx, cy = 320, 240  # 画像中心 (640x480の場合)
scale = 0.001       # 点群スケール補正（適宜調整）
z_scale = 1.0       # 奥行きの強調または抑制

# 点群が画像由来で、u,v,z が格納されていると仮定
# (MiDaS由来なら x= (u-cx)*z/fx, y=(v-cy)*z/fy で生成されている)
# これを「平行投影」風に補正
u = points[:, 0] * fx / np.maximum(points[:, 2], 1e-6) + cx
v = points[:, 1] * fy / np.maximum(points[:, 2], 1e-6) + cy
z = points[:, 2]

# 平行投影に変換
x_corr = (u - cx) * scale
y_corr = (v - cy) * scale
z_corr = z * z_scale

# 新しい点群を作成
points_corrected = np.stack([x_corr, y_corr, z_corr], axis=-1)
pcd_corr = o3d.geometry.PointCloud()
pcd_corr.points = o3d.utility.Vector3dVector(points_corrected)
pcd_corr.paint_uniform_color([0.7, 0.7, 0.7])

# 並べて比較表示
o3d.visualization.draw_geometries([pcd.translate((-1, 0, 0)), pcd_corr.translate((1, 0, 0))])
