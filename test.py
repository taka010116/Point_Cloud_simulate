import open3d as o3d
import numpy as np

import numpy as np

def obb_distance_points(obb, points):
    """
    OBB と各点の距離を返す（Open3Dのバージョン非依存）
    """
    # OBB の情報
    R = obb.R
    center = obb.center
    extents = obb.extent / 2  # ± extents/2 が OBB の範囲

    # 点を OBB 座標系に変換（軸に沿わせる）
    local = (points - center) @ R

    # 各軸で範囲 [-extents, +extents] を超えた分を距離にする
    delta = np.abs(local) - extents
    delta_clamped = np.maximum(delta, 0)

    # 3軸の合成距離
    dists = np.linalg.norm(delta_clamped, axis=1)
    return dists


def is_rectangular(cluster, surface_threshold=0.02):
    # OBB 計算
    obb = cluster.get_oriented_bounding_box()
    L1, L2, L3 = sorted(obb.extent)

    # ① 薄すぎる or 小さすぎる物体は除外
    if L1 < 0.01 or L2 < 0.01:
        return False
    
    # ② 異常比率（棒 or ペラ板）
    if L3 / L1 > 10:
        return False

    # ③ OBB 表面に点がどれだけ近いか
    points = np.asarray(cluster.points)
    dists = obb_distance_points(obb, points)
    close_ratio = np.mean(dists < surface_threshold)

    return close_ratio > 0.7



# --- main ---
pcd = o3d.io.read_point_cloud("tengun/modelC.ply")

# ノイズ除去
pcd, _ = pcd.remove_statistical_outlier(nb_neighbors=20, std_ratio=2.0)

# クラスタ
labels = np.array(pcd.cluster_dbscan(eps=0.03, min_points=20))
clusters = [pcd.select_by_index(np.where(labels == i)[0]) for i in range(labels.max()+1)]

rect_clusters = []
for c in clusters:
    if is_rectangular(c):
        rect_clusters.append(c)

# 結果表示
geos = []
for rc in rect_clusters:
    obb = rc.get_oriented_bounding_box()
    obb.color = (1, 0, 0)
    geos.append(rc)
    geos.append(obb)

o3d.visualization.draw_geometries(geos)
