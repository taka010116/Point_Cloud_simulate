import open3d as o3d
import numpy as np

# ノイズ除去済みの点群
pcd = o3d.io.read_point_cloud("tengun/output_dbscan_clean.ply")

# DBSCANでクラスタリング
labels = np.array(pcd.cluster_dbscan(eps=0.15, min_points=30))  # epsは密度に応じて調整

# 可視化用のジオメトリリスト
geoms = []

# クラスタごとに直方体判定
for lbl in np.unique(labels):
    if lbl == -1:
        continue  # ノイズは無視

    cluster_idx = np.where(labels == lbl)[0]
    cluster = pcd.select_by_index(cluster_idx)

    # Oriented Bounding Boxで直方体を取得
    obb = cluster.get_oriented_bounding_box()
    dimensions = obb.extent  # x, y, z の長さ

    # 直方体らしさの判定
    max_dim = max(dimensions)
    min_dim = min(dimensions)
    mid_dim = np.median(dimensions)

    # 例: 全ての辺が極端に小さくない場合のみ直方体と判定
    if min_dim / max_dim > 0.1:
        # ランダム色で可視化
        obb.color = (np.random.rand(), np.random.rand(), np.random.rand())
        geoms.append(cluster)  # 点群そのまま
        geoms.append(obb)      # 境界ボックス

# 可視化
o3d.visualization.draw_geometries(geoms)
