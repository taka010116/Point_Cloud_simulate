import open3d as o3d
import numpy as np
from sklearn.neighbors import KDTree

# 点群の読み込み
pcd = o3d.io.read_point_cloud("tengun/output_dbscan_clean.ply")
points = np.asarray(pcd.points)

# パラメータ
radius = 0.08  # 局所クラスタリングの距離閾値
min_points = 30  # 1クラスタの最小点数

# KDTreeを使った近傍探索
tree = KDTree(points)

# 点ごとにラベルを初期化
labels = -np.ones(len(points), dtype=int)
current_label = 0

def region_growing(idx):
    stack = [idx]
    labels[idx] = current_label
    while stack:
        point_idx = stack.pop()
        neighbors = tree.query_radius(points[point_idx].reshape(1, -1), r=radius)[0]
        for n in neighbors:
            if labels[n] == -1:
                labels[n] = current_label
                stack.append(n)

# 全点を走査してクラスタリング
for i in range(len(points)):
    if labels[i] == -1:
        region_growing(i)
        current_label += 1

# 小さいクラスタはノイズとして-1に戻す
unique, counts = np.unique(labels, return_counts=True)
for u, c in zip(unique, counts):
    if c < min_points:
        labels[labels == u] = -1

# ラベルごとに点群を分割
objects = []
for u in np.unique(labels):
    if u == -1:
        continue
    mask = labels == u
    obj = points[mask]
    pcd_obj = o3d.geometry.PointCloud()
    pcd_obj.points = o3d.utility.Vector3dVector(obj)
    objects.append(pcd_obj)

# 結果の可視化
colors = np.random.rand(len(objects), 3)
for i, obj in enumerate(objects):
    obj.paint_uniform_color(colors[i])
o3d.visualization.draw_geometries(objects)
