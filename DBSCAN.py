import open3d as o3d
import numpy as np
import argparse

def main():
    parser = argparse.ArgumentParser(description="DBSCANで点群をクリーンアップ")
    parser.add_argument("--input", type=str, default="tengun/output_clean.ply", help="入力点群ファイル")
    parser.add_argument("--output", type=str, default="tengun/cleanSan.ply", help="出力点群ファイル")
    parser.add_argument("--mode", type=str, choices=["none", "color"], default="none", help="削除点の可視化モード")
    args = parser.parse_args()

    pcd = o3d.io.read_point_cloud(args.input)

    #DBSCAN
    labels = np.array(pcd.cluster_dbscan(eps=1.0, min_points=50, print_progress=True))
    max_label = labels.max()
    print(f"Detected {max_label + 1} clusters")

    if max_label < 0:
        print("クラスタが見つかりませんでした。")
        return

    #最大クラスタ
    counts = [(i, np.sum(labels == i)) for i in range(max_label + 1)]
    counts.sort(key=lambda x: x[1], reverse=True)
    largest_cluster_label = counts[0][0]

    indices_keep = np.where(labels == largest_cluster_label)[0]
    indices_removed = np.where(labels != largest_cluster_label)[0]

    #出
    pcd_clean = pcd.select_by_index(indices_keep)

    print(f"Original points: {len(pcd.points)}, After DBSCAN: {len(pcd_clean.points)}")

    if args.mode == "color":
        pcd_colored = o3d.geometry.PointCloud()
        pcd_colored.points = pcd.points

        colors = np.ones((len(pcd.points), 3)) * 0.8
        colors[indices_removed] = [1, 0, 0]
        colors[indices_keep] = [1, 1, 1]

        pcd_colored.colors = o3d.utility.Vector3dVector(colors)

        print("削除点を赤色で可視化します。")
        o3d.visualization.draw_geometries([pcd_colored])
    else:
        o3d.visualization.draw_geometries([pcd_clean])
        
    o3d.io.write_point_cloud(args.output, pcd_clean)
    print(f"Saved cleaned point cloud to: {args.output}")

if __name__ == "__main__":
    main()
