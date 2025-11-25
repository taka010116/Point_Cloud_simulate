import open3d as o3d

# 点群データを読み込む
pcd = o3d.io.read_point_cloud("tengun/output.ply")

# 統計的アウトライア除去（孤立点の削除）
# nb_neighbors: 1点あたりの近傍点数
# std_ratio: 標準偏差の閾値。大きい値ほど緩く除去
pcd_clean, ind = pcd.remove_statistical_outlier(nb_neighbors=20, std_ratio=0.00001)

# 結果を表示
print(f"Before: {len(pcd.points)} points, After: {len(pcd_clean.points)} points")
o3d.visualization.draw_geometries([pcd_clean])

# クリーンな点群を保存
o3d.io.write_point_cloud("tengun/output_clean.ply", pcd_clean)
