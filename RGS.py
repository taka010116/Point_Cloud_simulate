import open3d as o3d
import numpy as np
from scipy.spatial import cKDTree
import matplotlib.pyplot as plt

# 点群読み込み
pcd = o3d.io.read_point_cloud("tengun/output_dbscan_clean.ply")
print("Original points:", np.asarray(pcd.points).shape[0])

# ダウンサンプリング
voxel_size = 0.01
pcd = pcd.voxel_down_sample(voxel_size)
points = np.asarray(pcd.points)
print("Downsampled points:", points.shape[0])

# 法線推定
pcd.estimate_normals(search_param=o3d.geometry.KDTreeSearchParamHybrid(radius=0.02, max_nn=30))
normals = np.asarray(pcd.normals)

# KDTree
tree = cKDTree(points)

# パラメータ（密集点群向け）
distance_threshold = 0.5
angle_threshold = np.deg2rad(45)

# ラベル初期化
labels = -1 * np.ones(len(points), dtype=int)
cluster_id = 0

for i in range(len(points)):
    if labels[i] != -1:
        continue
    queue = [i]
    labels[i] = cluster_id
    while queue:
        idx = queue.pop(0)
        neighbors = tree.query_ball_point(points[idx], distance_threshold)
        for n in neighbors:
            if labels[n] == -1:
                angle = np.arccos(np.clip(np.dot(normals[idx], normals[n]), -1.0, 1.0))
                if angle < angle_threshold:
                    labels[n] = cluster_id
                    queue.append(n)
    cluster_id += 1

print(f"Detected {cluster_id} objects")

# 物体ごとの情報表示
for cid in range(cluster_id):
    indices = np.where(labels == cid)[0]
    pts = points[indices]
    centroid = pts.mean(axis=0)
    print(f"Object {cid}: {len(indices)} points, centroid = {centroid}")

print("koko")
# 色付け
max_label = labels.max()
colors = plt.get_cmap("tab20")(labels / (max_label if max_label>0 else 1))
colors[labels < 0] = 0
#pcd.colors = o3d.utility.Vector3dVector(colors[:, :3])

# 可視化
o3d.visualization.draw_geometries([pcd])