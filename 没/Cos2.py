import os
import numpy as np
import open3d as o3d
from sklearn.metrics.pairwise import cosine_distances

def load_pointcloud(file_path):
    """PLYファイルを読み込み"""
    pcd = o3d.io.read_point_cloud(file_path)
    if pcd.is_empty():
        raise FileNotFoundError(f"点群ファイルを読み込めませんでした: {file_path}")
    return np.asarray(pcd.points)

def get_aabb_size(pc):
    """点群のAABBサイズ（幅・高さ・奥行き）を返す"""
    min_bound = np.min(pc, axis=0)
    max_bound = np.max(pc, axis=0)
    size = max_bound - min_bound
    return size, min_bound, max_bound

def scale_to_match(candidate_pc, target_pc):
    """
    ターゲット点群を候補点群の大きさに合わせる
    AABBベースでスケーリング
    """
    candidate_size, cand_min, cand_max = get_aabb_size(candidate_pc)
    target_size, targ_min, targ_max = get_aabb_size(target_pc)

    # スケール比（軸ごとに計算）
    scale = candidate_size / (target_size + 1e-9)

    # ターゲット点群の中心を原点へ移動
    targ_center = (targ_min + targ_max) / 2
    centered = target_pc - targ_center

    # スケーリング
    scaled = centered * scale

    # 候補点群の中心に合わせる
    cand_center = (cand_min + cand_max) / 2
    aligned = scaled + cand_center

    return aligned

def cosine_distance(pc1, pc2):
    """
    2つの点群のコサイン距離を計算
    点数が異なる場合は、ランダムに揃える
    """
    n = min(len(pc1), len(pc2))
    if n == 0:
        return 1.0  # 空点群の場合は最大距離

    # サンプリングで点数を揃える
    idx1 = np.random.choice(len(pc1), n, replace=False)
    idx2 = np.random.choice(len(pc2), n, replace=False)
    pc1_sample = pc1[idx1]
    pc2_sample = pc2[idx2]

    # コサイン距離計算
    dist = cosine_distances(pc1_sample, pc2_sample).mean()
    return dist

if __name__ == "__main__":
    # === 設定 ===
    target_file = "cube2.ply"   # ターゲット点群
    kouho_dir = "kouho"         # 候補点群フォルダ

    # ターゲット点群を読み込み
    target_pc = load_pointcloud(target_file)

    results = []

    # kouhoフォルダ内のすべてのplyファイルを処理
    for fname in os.listdir(kouho_dir):
        if fname.endswith(".ply"):
            cand_path = os.path.join(kouho_dir, fname)

            # 候補点群を読み込み
            candidate_pc = load_pointcloud(cand_path)

            # ターゲットを候補の大きさにスケーリング
            scaled_target = scale_to_match(candidate_pc, target_pc)

            # コサイン距離を計算
            dist = cosine_distance(scaled_target, candidate_pc)

            results.append((fname, dist))
            print(f"{fname} とのコサイン距離: {dist:.6f}")

    # 一番類似度が高い（距離が最小）を表示
    if results:
        best = min(results, key=lambda x: x[1])
        print(f"\n最も類似しているのは {best[0]} (距離 {best[1]:.6f})")
