import cv2
import numpy as np
import open3d as o3d

# --- 入力 ---
rgb = cv2.imread("rgb/100.png")[:,:,::-1]       # RGB画像
depth_rel = cv2.imread("depth/100.png", cv2.IMREAD_UNCHANGED).astype(np.float32)

H, W = depth_rel.shape

# --- カメラ内部行列 ---
fov = 50.0  # 例: 水平方向の視野角
fx = fy = W / (2.0 * np.tan(np.deg2rad(fov)/2))
cx, cy = W/2.0, H/2.0
K = np.array([[fx, 0, cx],
              [0, fy, cy],
              [0,  0,  1]])

# --- スケール調整（中央値合わせの例） ---
median_depth = np.median(depth_rel[np.isfinite(depth_rel)])
scale_s = 3.0 / (median_depth + 1e-9)
depth_scaled = depth_rel * scale_s

# --- 点群生成関数 ---
def depth_to_pointcloud(rgb, depth, K):
    h, w = depth.shape
    u = np.arange(w)
    v = np.arange(h)
    uu, vv = np.meshgrid(u, v)

    fx = K[0,0]; fy = K[1,1]; cx = K[0,2]; cy = K[1,2]
    z = depth
    mask = np.isfinite(z) & (z > 0.01) & (z < 50.0)

    x = (uu - cx) * z / fx
    y = (vv - cy) * z / fy
    xyz = np.stack((x, y, z), axis=2)
    pts = xyz[mask]
    colors = rgb.reshape(-1,3)[mask.reshape(-1)] / 255.0

    pcd = o3d.geometry.PointCloud()
    pcd.points = o3d.utility.Vector3dVector(pts)
    pcd.colors = o3d.utility.Vector3dVector(colors)
    return pcd

pcd = depth_to_pointcloud(rgb, depth_scaled, K)

# --- ポスト処理 ---
pcd, ind = pcd.remove_statistical_outlier(nb_neighbors=20, std_ratio=2.0)
pcd = pcd.voxel_down_sample(voxel_size=0.02)
pcd.estimate_normals(search_param=o3d.geometry.KDTreeSearchParamHybrid(radius=0.05, max_nn=30))

# --- 保存 & 可視化 ---
o3d.io.write_point_cloud("Box_pcd.ply", pcd)
o3d.visualization.draw_geometries([pcd])
print("Box_pcd.ply に保存しました")
