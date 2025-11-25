# chamfer_kouho.py
import os
import argparse
import numpy as np
import open3d as o3d
from scipy.spatial import cKDTree
import glob

EPS = 1e-9

def load_point_cloud(filepath):
    pcd = o3d.io.read_point_cloud(filepath)
    if pcd.is_empty():
        raise FileNotFoundError(f"点群が空または読み込めません: {filepath}")
    return np.asarray(pcd.points)

def get_aabb_size(pc):
    min_b = np.min(pc, axis=0)
    max_b = np.max(pc, axis=0)
    size = max_b - min_b
    center = (min_b + max_b) / 2.0
    return size, min_b, max_b, center

def scale_target_to_candidate(target_pc, candidate_pc, isotropic=True):
    cand_size, cand_min, cand_max, cand_center = get_aabb_size(candidate_pc)
    targ_size, targ_min, targ_max, targ_center = get_aabb_size(target_pc)

    if isotropic:
        # AABB の "対角長" の比を使う（等方スケール）
        cand_diag = np.linalg.norm(cand_size)
        targ_diag = np.linalg.norm(targ_size) + EPS
        scale = cand_diag / targ_diag
        centered = target_pc - targ_center
        scaled = centered * scale
        aligned = scaled + cand_center
        return aligned, scale
    else:
        scale_vec = cand_size / (targ_size + EPS)
        centered = target_pc - targ_center
        scaled = centered * scale_vec
        aligned = scaled + cand_center
        return aligned, scale_vec

def chamfer_distance(pc1, pc2, max_samples=5000):
    if len(pc1) == 0 or len(pc2) == 0:
        return float("inf")

    def subsample(pc):
        n = len(pc)
        if n > max_samples:
            idx = np.random.choice(n, max_samples, replace=False)
            return pc[idx]
        return pc

    s1 = subsample(pc1)
    s2 = subsample(pc2)

    tree1 = cKDTree(s1)
    tree2 = cKDTree(s2)

    d12, _ = tree2.query(s1, k=1)
    d21, _ = tree1.query(s2, k=1) 

    # 平均二乗距離の和
    return float(np.mean(d12**2) + np.mean(d21**2))


def main(target_file, kouho_dir, save_scaled=True, isotropic=True, max_samples=5000):
    # ファイルチェック
    if not os.path.isfile(target_file):
        raise FileNotFoundError(f"ターゲットファイルが見つかりません: {target_file}")
    if not os.path.isdir(kouho_dir):
        raise FileNotFoundError(f"候補フォルダが見つかりません: {kouho_dir}")

    #読み込み
    target_pc = load_point_cloud(target_file)
    kouho_paths = sorted(glob.glob(os.path.join(kouho_dir, "*.ply")))
    if len(kouho_paths) == 0:
        raise FileNotFoundError(f"候補フォルダに .ply ファイルが見つかりません: {kouho_dir}")
    
    scaled_dir = "scaled_targets"
    if save_scaled:
        os.makedirs(scaled_dir, exist_ok=True)

    results = []
    for kp in kouho_paths:
        name = os.path.basename(kp)
        try:
            cand_pc = load_point_cloud(kp)
        except Exception as e:
            print(f"[スキップ] {name} を読み込めませんでした: {e}")
            continue

        #大きさ
        scaled_target, used_scale = scale_target_to_candidate(target_pc, cand_pc, isotropic=isotropic)

        #計算
        dist = chamfer_distance(scaled_target, cand_pc, max_samples=max_samples)
        results.append((name, dist, used_scale))

        if save_scaled:
            outname = os.path.splitext(name)[0] + "_scaled_target.ply"
            outpath = os.path.join(scaled_dir, outname)
            pcd = o3d.geometry.PointCloud()
            pcd.points = o3d.utility.Vector3dVector(scaled_target)
            o3d.io.write_point_cloud(outpath, pcd)

        print(f"{name}: Chamfer = {dist:.6e}, scale = {used_scale}")

    results.sort(key=lambda x: x[1])
    print("\n--- 上位結果（距離が小さいほど類似） ---")
    for name, dist, scale in results[:10]:
        print(f"{name}: Chamfer={dist:.6e}, scale={scale}")

    best = results[0]
    print(f"\n最も類似しているファイル: {best[0]}, Chamfer = {best[1]:.6e}, scale = {best[2]}")
    return results

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="ターゲットを kouho 内の各候補にスケーリングして Chamfer 比較する")
    parser.add_argument("target", help="ターゲット PLY ファイル (例: ensui.ply)")
    parser.add_argument("--kouho", default="kouho", help="候補フォルダ (デフォルト: kouho)")
    parser.add_argument("--no-save", action="store_true", help="スケーリング済みターゲットを保存しない")
    parser.add_argument("--non-isotropic", action="store_true", help="等方スケーリングではなく軸ごとの非等方スケーリングにする")
    parser.add_argument("--max-samples", type=int, default=5000, help="Chamfer 計算時の最大サンプリング点数 (デフォルト 5000)")
    args = parser.parse_args()

    main(args.target, args.kouho, save_scaled=(not args.no_save), isotropic=(not args.non_isotropic), max_samples=args.max_samples)
