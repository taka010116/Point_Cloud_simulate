import open3d as o3d
import numpy as np 

# 点群の読み込み
pcd = o3d.io.read_point_cloud("tengun/100.ply")

# スケーリング前のサイズ確認
bbox_before = pcd.get_axis_aligned_bounding_box()
print("拡大前サイズ:", bbox_before.get_extent())

# 中心基準で100倍スケーリング
pcd.scale(100.0, center=pcd.get_center())

# スケーリング後のサイズ確認
bbox_after = pcd.get_axis_aligned_bounding_box()
print("拡大後サイズ:", bbox_after.get_extent())

# 点群の座標サンプル（最初の5点だけ表示）
points = np.asarray(pcd.points)
print("点群サンプル座標（先頭5点）:")
print(points[:5])

# 保存
o3d.io.write_point_cloud("100_scaled.ply", pcd)

# 表示（比較のために2つ並べてもOK）
o3d.visualization.draw_geometries([pcd])
