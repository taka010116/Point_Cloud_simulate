import open3d as o3d
import argparse
import os
import sys

def main():
    parser = argparse.ArgumentParser(description="点群データ(.ply)を表示するプログラム")
    parser.add_argument("input", help="表示する点群ファイル(.ply)のパス")
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"エラー")
        sys.exit(1)

    pcd = o3d.io.read_point_cloud(args.input)

    if pcd.is_empty():
        print("エラー: 点群が読み込めませんでした")
        sys.exit(1)

    o3d.visualization.draw_geometries([pcd])

if __name__ == "__main__":
    main()
