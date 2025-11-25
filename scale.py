import numpy as np
import open3d as o3d

def load_pointcloud(file_path):
    """PLYファイルを読み込み"""
    pcd = o3d.io.read_point_cloud(file_path)
    return np.asarray(pcd.points)

def save_pointcloud(pc, file_path):
    """PLYファイルとして保存"""
    pcd = o3d.geometry.PointCloud()
    pcd.points = o3d.utility.Vector3dVector(pc)
    o3d.io.write_point_cloud(file_path, pcd)

def get_aabb_size(pc):
    """点群のAABBサイズ（幅・高さ・奥行き）を返す"""
    min_bound = np.min(pc, axis=0)
    max_bound = np.max(pc, axis=0)
    size = max_bound - min_bound
    return size, min_bound, max_bound

def scale_to_match(target_pc, candidate_pc):
    """
    候補点群の大きさをターゲット点群に合わせる
    AABBベースでスケーリング
    """
    target_size, _, _ = get_aabb_size(target_pc)
    candidate_size, cand_min, cand_max = get_aabb_size(candidate_pc)

    # スケール比（軸ごとに計算）
    scale = target_size / (candidate_size + 1e-9)  # 0割回避

    # 候補点群の中心を原点へ移動
    cand_center = (cand_min + cand_max) / 2
    centered = candidate_pc - cand_center

    # スケーリング
    scaled = centered * scale

    # ターゲット点群の中心に合わせる
    target_center = (np.min(target_pc, axis=0) + np.max(target_pc, axis=0)) / 2
    aligned = scaled + target_center

    return aligned

# ===== 実行例 =====
if __name__ == "__main__":
    # ターゲットと候補の点群を読み込み
    target_pc = load_pointcloud("cube2.ply")
    candidate_pc = load_pointcloud("kouho/cube.ply")

    # 候補をターゲットにスケーリング
    aligned_pc = scale_to_match(target_pc, candidate_pc)

    # 保存
    save_pointcloud(aligned_pc, "cubeScale.ply")

    print("ensui.ply を cube.ply にスケーリングして ensui_scaled.ply として保存しました。")
