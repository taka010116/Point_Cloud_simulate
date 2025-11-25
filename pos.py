import open3d as o3d

# 点群読み込み
pcd = o3d.io.read_point_cloud("models/obj2.ply")

# 法線推定（必要）
pcd.estimate_normals(search_param=o3d.geometry.KDTreeSearchParamHybrid(radius=0.05, max_nn=30))

# Poisson再構成
mesh, densities = o3d.geometry.TriangleMesh.create_from_point_cloud_poisson(pcd, depth=5)
print(mesh)

# 表示
o3d.visualization.draw_geometries([mesh])
