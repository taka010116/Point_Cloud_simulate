import open3d as o3d
import numpy as np
import random

# ----------------------------
# 基本設定
# ----------------------------
#vis = o3d.visualization.VisualizerWithKeyCallback()
vis = o3d.visualization.Visualizer()
vis.create_window(window_name="点群シミュレーション", width=800, height=600)

objects = {}
object_id = 0
render_option = vis.get_render_option()
render_option.point_size = 5.0  # 点サイズ大きめ
render_option.background_color = np.asarray([0.1, 0.1, 0.1])  # 背景を濃いグレー

def random_color():
    return [random.random(), random.random(), random.random()]

# 安定して表示するための更新用関数
def safe_add_geometry(geo):
    vis.add_geometry(geo, reset_bounding_box=False)
    vis.update_renderer()

# ----------------------------
# 平面作成関数
# ----------------------------
def create_plane(name=None, width=1.0, height=1.0, resolution=10):
    global object_id
    x = np.linspace(-width/2, width/2, resolution)
    y = np.linspace(-height/2, height/2, resolution)
    xv, yv = np.meshgrid(x, y)
    zv = np.zeros_like(xv)
    points = np.vstack((xv.flatten(), yv.flatten(), zv.flatten())).T

    plane = o3d.geometry.PointCloud()
    plane.points = o3d.utility.Vector3dVector(points)
    plane.paint_uniform_color([1.0, 0.0, 0.0])  # 赤色
    plane.translate([0, 0, 0.01])  # Z軸に少し浮かせる

    obj_name = name if name else f"plane_{object_id}"
    objects[obj_name] = plane
    vis.add_geometry(plane, reset_bounding_box=False)
    vis.update_renderer()
    object_id += 1
    print(f"{obj_name} を作成しました")
    return plane

def create_cube(name=None, size=1.0, resolution=10):
    global object_id
    # 立方体メッシュを作成
    mesh = o3d.geometry.TriangleMesh.create_box(width=size, height=size, depth=size)
    mesh.compute_vertex_normals()
    mesh.paint_uniform_color(random_color())

    # メッシュを点群に変換
    pcd = mesh.sample_points_uniformly(number_of_points=resolution**3)
    pcd.translate([0, 0, size/2])  # 少し浮かせて床と被らないように

    obj_name = name if name else f"cube_{object_id}"
    objects[obj_name] = pcd
    vis.add_geometry(pcd, reset_bounding_box=False)
    vis.update_renderer()
    object_id += 1
    print(f"{obj_name} を作成しました")
    return pcd

# ----------------------------
# PLYファイル追加関数
# ----------------------------
def add_ply(path, name=None):
    global object_id
    ply = o3d.io.read_point_cloud(path)
    obj_name = name if name else f"ply_{object_id}"
    objects[obj_name] = ply
    safe_add_geometry(ply)
    object_id += 1
    print(f"{obj_name} を追加しました")
    return ply

# ----------------------------
# オブジェクト移動関数
# ----------------------------
def move_object(name, translation):
    if name in objects:
        objects[name].translate(translation, relative=True)
        vis.update_geometry(objects[name])
        vis.update_renderer()
        print(f"{name} を {translation} 移動しました")
    else:
        print(f"{name} が存在しません")

# ----------------------------
# キー操作
# ----------------------------
def add_sample_plane(vis):
    create_plane(width=1.0, height=1.0, resolution=1)

def add_sample_cube(vis):
    create_cube(size=1.0, resolution=20)


def move_last_object(vis):
    if objects:
        last_name = list(objects.keys())[-1]
        move_object(last_name, [0.5, 0, 0])

# キーに関数割り当て
vis.register_key_callback(ord("P"), add_sample_plane)
vis.register_key_callback(ord("M"), move_last_object)
vis.register_key_callback(ord("C"), add_sample_cube)

# ----------------------------
# メインループ
# ----------------------------
print("操作方法:")
print("  Pキー : サンプル平面追加")
print("  Mキー : 最後に追加したオブジェクトを +x方向に移動")
print("  Qキー : 終了")

vis.run()
vis.destroy_window()