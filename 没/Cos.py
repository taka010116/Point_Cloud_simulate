import numpy as np
from sklearn.metrics.pairwise import cosine_distances
import os
import open3d as o3d

def load_pointcloud(file_path):
    """
    点群ファイルを読み込む (PLY形式に対応)
    """
    try:
        pcd = o3d.io.read_point_cloud(file_path)
        return np.asarray(pcd.points)
    except Exception as e:
        print(f"Error loading {file_path}: {e}")
        return None

def normalize_pointcloud(pc):
    """
    点群を正規化（位置とスケール）
    - 重心を原点に移動
    - 最大距離で割ってスケーリング
    """
    centroid = np.mean(pc, axis=0)
    pc_centered = pc - centroid
    max_dist = np.max(np.linalg.norm(pc_centered, axis=1))
    if max_dist > 0:
        pc_normalized = pc_centered / max_dist
    else:
        pc_normalized = pc_centered
    return pc_normalized

def pointcloud_to_feature(pc):
    """
    点群を特徴ベクトルに変換
    - 正規化後の分散（広がり具合）
    """
    pc_norm = normalize_pointcloud(pc)
    variances = np.var(pc_norm, axis=0)  # (x, y, z)の分散
    return variances

def cosine_distance(vec1, vec2):
    """
    2つのベクトルのコサイン距離
    """
    return cosine_distances([vec1], [vec2])[0, 0]

def find_most_similar_cosine(target_pc, candidate_dir="./kouho/"):
    """
    ターゲット点群と候補群から最も類似する点群を探す
    """
    target_feat = pointcloud_to_feature(target_pc)

    best_file = None
    best_score = float("inf")

    for filename in os.listdir(candidate_dir):
        if not filename.endswith(".ply"):
            continue
        filepath = os.path.join(candidate_dir, filename)
        candidate_pc = load_pointcloud(filepath)
        if candidate_pc is None or len(candidate_pc) == 0:
            continue

        feat = pointcloud_to_feature(candidate_pc)
        score = cosine_distance(target_feat, feat)
        print(f"{filename}: コサイン距離 = {score:.4f}")

        if score < best_score:
            best_score = score
            best_file = filename

    return best_file, best_score


# ===== 実行例 =====
if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("使い方: python Cos.py target.ply")
        sys.exit(1)

    target_file = sys.argv[1]
    target_pc = load_pointcloud(target_file)

    if target_pc is not None and len(target_pc) > 0:
        best_file, score = find_most_similar_cosine(target_pc, candidate_dir="./kouho/")
        print(f"\n最も類似しているファイル: {best_file}, コサイン距離 = {score:.4f}")
    else:
        print("ターゲット点群を読み込めませんでした。")
