import open3d as o3d
import numpy as np
import copy

# 点群読み込み
pcd = o3d.io.read_point_cloud("tengun/San.ply")
pcd_original = copy.deepcopy(pcd)

eps = 0.001
min_points = 2

def update_pcd(vis):
    global eps, min_points, pcd, pcd_original
    
    # DBSCANクラスタリング
    labels = np.array(pcd_original.cluster_dbscan(eps=eps, min_points=min_points, print_progress=False))
    max_label = labels.max()
    
    # 色付け
    if max_label >= 0:
        colors = np.random.rand(max_label + 1, 3)
        point_colors = np.array([colors[label] if label >= 0 else [0, 0, 0] for label in labels])
    else:
        point_colors = np.zeros((len(pcd_original.points), 3))
    
    pcd.colors = o3d.utility.Vector3dVector(point_colors)
    
    vis.update_geometry(pcd)
    return False

def increase_eps(vis):
    global eps
    eps += 0.01
    print(f"eps={eps:.2f}")
    update_pcd(vis)
    return False

def decrease_eps(vis):
    global eps
    eps = max(0.01, eps - 0.01)
    print(f"eps={eps:.2f}")
    update_pcd(vis)
    return False

def increase_min(vis):
    global min_points
    min_points += 1
    print(f"min_points={min_points}")
    update_pcd(vis)
    return False

def decrease_min(vis):
    global min_points
    min_points = max(1, min_points - 1)
    print(f"min_points={min_points}")
    update_pcd(vis)
    return False

# ビジュアライザ設定
vis = o3d.visualization.VisualizerWithKeyCallback()
vis.create_window("DBSCAN Real-time Viewer")
vis.add_geometry(pcd)

# キー割り当て
vis.register_key_callback(ord("E"), increase_eps)  # eps++
vis.register_key_callback(ord("Q"), decrease_eps)  # eps--
vis.register_key_callback(ord("M"), increase_min)  # min_points++
vis.register_key_callback(ord("N"), decrease_min)  # min_points--

update_pcd(vis)
vis.run()
vis.destroy_window()
