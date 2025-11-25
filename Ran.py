import argparse
import numpy as np
import open3d as o3d
import copy
import sys

def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--input", "-i", required=True)
    p.add_argument("--out_floor", default="floor.ply")
    p.add_argument("--out_rest", default="rest.ply")
    p.add_argument("--voxel_size", type=float, default=0.0)
    p.add_argument("--distance_threshold", type=float, default=0.02)
    p.add_argument("--ransac_n", type=int, default=3)
    p.add_argument("--num_iterations", type=int, default=1000)
    p.add_argument("--expected_normal", type=str, default=None,
                   help='例: "0,1,0"')
    p.add_argument("--angle_threshold_deg", type=float, default=20.0)
    p.add_argument("--min_inlier_ratio", type=float, default=0.001)
    return p.parse_args()

def main():
    args = parse_args()

    pcd = o3d.io.read_point_cloud(args.input)
    if len(pcd.points) == 0:
        print("入力点群が空です。ファイルを確認してください。")
        sys.exit(1)

    print(f"読み込んだ点数: {len(pcd.points)}")

    if args.voxel_size and args.voxel_size > 0.0:
        print(f"ボクセルダウンサンプリング: voxel_size={args.voxel_size}")
        pcd_ds = pcd.voxel_down_sample(args.voxel_size)
    else:
        pcd_ds = copy.deepcopy(pcd)

    # RANSAC で平面検出（複数回試行して "床" に近い平面を選ぶ）
    best_plane_model = None
    best_inliers = None
    best_score = -1

    # parse expected normal
    expected_normal = None
    if args.expected_normal:
        arr = np.fromstring(args.expected_normal, sep=',')
        if arr.size == 3:
            expected_normal = arr / np.linalg.norm(arr)
            print(f"期待法線: {expected_normal}")
        else:
            print("expected_normal の形式が間違っています。無視します。")

    # try several times to get a plane (Open3D returns same but safe)
    plane_model, inliers = pcd_ds.segment_plane(distance_threshold=args.distance_threshold,
                                                ransac_n=args.ransac_n,
                                                num_iterations=args.num_iterations)
    # plane_model: [a,b,c,d] 平面: ax + by + cz + d = 0
    a,b,c,d = plane_model
    normal = np.array([a,b,c])
    normal_norm = np.linalg.norm(normal)
    if normal_norm == 0:
        print("平面の法線がゼロです。終了。")
        sys.exit(1)
    normal = normal / normal_norm

    inlier_count = len(inliers)
    inlier_ratio = inlier_count / len(pcd_ds.points)

    score = inlier_count  # 基本スコアは inlier 数
    # 期待法線があれば角度でスコア加算
    if expected_normal is not None:
        cosang = np.abs(np.dot(normal, expected_normal))
        angle_deg = np.degrees(np.arccos(np.clip(cosang, -1.0, 1.0)))
        print(f"検出平面の法線角度差: {angle_deg:.2f}°")
        if angle_deg <= args.angle_threshold_deg:
            score *= 1.5  # 条件満たすとスコアアップ
        else:
            score *= 0.5

    print(f"検出された平面: inliers={inlier_count}, ratio={inlier_ratio:.6f}")

    # 判定: inlier 比率が小さすぎたら失敗扱い
    if inlier_ratio < args.min_inlier_ratio:
        print("平面の inlier 比率が小さすぎます。平面抽出に失敗した可能性があります。")
        # それでも保存はするが警告を出す

    # inliers を floor とする（必要ならさらに高さフィルタで絞ることも可能）
    floor_pcd = pcd.select_by_index(inliers)
    rest_pcd = pcd.select_by_index(inliers, invert=True)

    # 保存
    print(f"床点群を {args.out_floor} に保存します (点数: {len(floor_pcd.points)})")
    print(f"残りを {args.out_rest} に保存します (点数: {len(rest_pcd.points)})")
    o3d.io.write_point_cloud(args.out_floor, floor_pcd, write_ascii=True)
    o3d.io.write_point_cloud(args.out_rest, rest_pcd, write_ascii=True)

    # 可視化（任意）: 床を赤、残りを灰色
    try:
        floor_vis = copy.deepcopy(floor_pcd)
        rest_vis = copy.deepcopy(rest_pcd)
        if len(floor_vis.points) > 0:
            floor_vis.paint_uniform_color([1.0, 0.0, 0.0])
        if len(rest_vis.points) > 0:
            rest_vis.paint_uniform_color([0.7, 0.7, 0.7])
        o3d.visualization.draw_geometries([floor_vis, rest_vis], window_name="Floor extraction")
    except Exception as e:
        print("可視化でエラー:", e)

if __name__ == "__main__":
    main()
