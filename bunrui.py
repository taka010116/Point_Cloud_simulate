#!/usr/bin/env python3
"""
sparse_to_green_auto.py

点群のスケールに基づいて、自動的に「疎な点」を検出して緑に着色するプログラム。

使い方:
python3 sparse_to_green_auto.py --input input.ply --output output_colored.ply

オプション:
--radius 手動で半径を指定する場合 (自動計算を上書き)
--min-neighbors 密とみなす最小近傍点数 (デフォルト: 5)
"""

import argparse
import numpy as np
import open3d as o3d
import sys

def estimate_scale(pcd):
    """
    点群のスケール（全体の大きさ）を推定する。
    対軸バウンディングボックスの対角線長を返す。
    """
    bbox = pcd.get_axis_aligned_bounding_box()
    min_bound = bbox.min_bound
    max_bound = bbox.max_bound
    scale = np.linalg.norm(max_bound - min_bound)
    return scale

def mark_sparse_points(pcd, radius, min_neighbors=5):
    """
    pcd: open3d.geometry.PointCloud
    radius: 検索半径
    min_neighbors: 密とみなす最小近傍点数
    """
    pts = np.asarray(pcd.points)
    n = pts.shape[0]
    if n == 0:
        raise ValueError("点群に点がありません。")

    if not pcd.has_colors():
        colors = np.tile(np.array([0.7, 0.7, 0.7]), (n, 1))
    else:
        colors = np.asarray(pcd.colors).copy()

    kdt = o3d.geometry.KDTreeFlann(pcd)
    sparse_mask = np.zeros(n, dtype=bool)

    for i in range(n):
        _, idx, _ = kdt.search_radius_vector_3d(pcd.points[i], radius)
        if len(idx) < min_neighbors:
            sparse_mask[i] = True

    colors[sparse_mask] = np.array([0.0, 1.0, 0.0])
    pcd.colors = o3d.utility.Vector3dVector(colors)
    return pcd, sparse_mask

def parse_args():
    p = argparse.ArgumentParser(description="点群の疎な点を緑に着色する (スケール自動調整付き)")
    p.add_argument("--input", "-i", required=True, help="入力 PLY ファイル")
    p.add_argument("--output", "-o", default="out_colored.ply", help="出力 PLY ファイル")
    p.add_argument("--radius", "-r", type=float, default=None, help="近傍検索の半径（自動計算を上書き）")
    p.add_argument("--min-neighbors", "-m", type=int, default=5, help="密と判定する最小近傍点数")
    p.add_argument("--no-vis", action="store_true", help="結果の可視化を行わない")
    return p.parse_args()

def main():
    args = parse_args()

    pcd = o3d.io.read_point_cloud(args.input)
    if pcd.is_empty():
        print("点群が空か、読み込みに失敗しました。", file=sys.stderr)
        sys.exit(1)

    n_points = len(pcd.points)
    print(f"読み込み成功: {args.input}")
    print(f"点数: {n_points}")

    # スケール自動推定
    scale = estimate_scale(pcd)
    auto_radius = scale * 0.05  # スケールの1%を基準に半径を決定
    radius = args.radius if args.radius is not None else auto_radius

    print(f"推定スケール: {scale:.5f}")
    if args.radius is None:
        print(f"→ 自動設定された radius = {radius:.5f} (スケールの1%)")
    else:
        print(f"→ 手動設定された radius = {radius:.5f}")
    print(f"min_neighbors = {args.min_neighbors}")

    pcd_colored, mask = mark_sparse_points(pcd, radius, args.min_neighbors)

    n_sparse = int(mask.sum())
    print(f"疎な点の数: {n_sparse} / {n_points} ({100 * n_sparse / n_points:.2f}%)")

    if o3d.io.write_point_cloud(args.output, pcd_colored):
        print(f"結果を保存しました: {args.output}")
    else:
        print("保存に失敗しました。", file=sys.stderr)

    if not args.no_vis:
        print("可視化中... (緑が疎な点)")
        o3d.visualization.draw_geometries([pcd_colored])

if __name__ == "__main__":
    main()
