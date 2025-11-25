import open3d as o3d
import numpy as np

# 点群の読み込み
pcd = o3d.io.read_point_cloud("tengun/100.ply")

# 点群のサイズ確認
bbox = pcd.get_axis_aligned_bounding_box()
print("Bounding box min:", bbox.min_bound)
print("Bounding box max:", bbox.max_bound)
print("サイズ:", bbox.get_extent())

# 平面推定
plane_model, inliers = pcd.segment_plane(
    distance_threshold=0.000001,  # 閾値は調整してください
    ransac_n=3,
    num_iterations=1000
)
[a, b, c, d] = plane_model
print(f"Plane equation: {a:.2f}x + {b:.2f}y + {c:.2f}z + {d:.2f} = 0")

# numpy配列に変換
colors = np.asarray(pcd.colors)
if colors.shape[0] == 0:
    # もし色がなければ白で初期化
    pcd.paint_uniform_color([0.8, 0.8, 0.8])
    colors = np.asarray(pcd.colors)

# インライアを赤色に変更
colors[inliers] = [1.0, 0.0, 0.0]

# 可視化（元の点群のまま、インライアは赤）
o3d.visualization.draw_geometries([pcd],
                                  zoom=0.8,
                                  front=[-0.4999, -0.1659, -0.8499],
                                  lookat=[2.1813, 2.0619, 2.0999],
                                  up=[0.1204, -0.9852, 0.1215])
