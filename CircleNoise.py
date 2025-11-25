#!/usr/bin/env python3
"""
radius_outlier_filter.py

Open3D を用いて、半径ベースの外れ値除去を行い、
外れ値を緑色で可視化して保存するプログラム。

使い方:
python3 radius_outlier_filter.py --input input.ply --radius 0.05 --nb_points 16
"""

import argparse
import open3d as o3d
import numpy as np
import os

def visualize_inlier_outlier(pcd, ind):
    """外れ値を緑、残りを灰色で可視化"""
    inlier_cloud = pcd.select_by_index(ind)
    outlier_cloud = pcd.select_by_index(ind, invert=True)

    inlier_cloud.paint_uniform_color([0.7, 0.7, 0.7])  # 灰色
    outlier_cloud.paint_uniform_color([0.0, 1.0, 0.0])  # 緑

    print(f"残留点数: {len(inlier_cloud.points)}")
    print(f"除去点数: {len(outlier_cloud.points)}")
    o3d.visualization.draw_geometries([inlier_cloud, outlier_cloud])

def main():
    parser = argparse.ArgumentParser(description="Open3D の半径ベース外れ値除去")
    parser.add_argument("--input", "-i", required=True, help="入力PLYファイル")
    parser.add_argument("--radius", "-r", type=float, default=0.05, help="半径 (例: 0.05)")
    parser.add_argument("--nb_points", "-n", type=int, default=16, help="球内部の最小点数 (しきい値)")
    parser.add_argument("--output", "-o", default=None, help="出力PLYファイル (自動生成可)")
    parser.add_argument("--no-vis", action="store_true", help="可視化をスキップ")
    args = parser.parse_args()

    print("=== Radius-based Outlier Removal ===")
    print(f"入力: {args.input}")
    print(f"radius = {args.radius}, nb_points = {args.nb_points}")

    pcd = o3d.io.read_point_cloud(args.input)
    if pcd.is_empty():
        print("点群の読み込みに失敗しました。ファイルを確認してください。")
        return

    print(f"点群読み込み成功: {len(pcd.points)} 点")

    # 外れ値除去
    cl, ind = pcd.remove_radius_outlier(nb_points=args.nb_points, radius=args.radius)

    print(f"残留点数: {len(ind)} / {len(pcd.points)}")

    # 結果保存
    if args.output is None:
        base, ext = os.path.splitext(args.input)
        args.output = f"{base}_filtered{ext}"

    o3d.io.write_point_cloud(args.output, cl)
    print(f"フィルタ後の点群を保存しました: {args.output}")

    # 可視化
    if not args.no_vis:
        visualize_inlier_outlier(pcd, ind)

if __name__ == "__main__":
    main()
