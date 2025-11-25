import numpy as np
from PyQt5 import QtWidgets, QtCore
import pyqtgraph.opengl as gl
import open3d as o3d

# ------------------------------
# アプリケーション初期化
# ------------------------------
app = QtWidgets.QApplication([])
main_widget = QtWidgets.QWidget()
layout = QtWidgets.QVBoxLayout()
main_widget.setLayout(layout)


w = gl.GLViewWidget()
w.show()
w.setWindowTitle("PointCloud on Plane (Click Select + WASD)")
w.setCameraPosition(distance=8)


# ------------------------------
# 平面作成（最初から）
# ------------------------------
# 平面サイズ
btn_obb = QtWidgets.QPushButton("Generate OBBs")
layout.addWidget(btn_obb)

main_widget.show()
main_widget.setWindowTitle("PointCloud with OBBs (Click + WASD + XYZ + RF)")


plane_size = 2.0
x = np.linspace(-plane_size/2, plane_size/2, 2)
y = np.linspace(-plane_size/2, plane_size/2, 2)
X, Y = np.meshgrid(x, y)
Z = np.zeros_like(X)
verts = np.column_stack([X.flatten(), Y.flatten(), Z.flatten()])
faces = np.array([[0,1,2], [1,3,2]])

plane_mesh = gl.GLMeshItem(vertexes=verts, faces=faces,
                           faceColor=(0.8,0.8,0.8,0.5), smooth=False,
                           drawEdges=True)
w.addItem(plane_mesh)

import os
import glob
import numpy as np
import pyqtgraph.opengl as gl
import open3d as o3d

point_items = []
pick_spheres = []
centers = []
original_colors = []
selected_index = None
obb_meshes = []

# models フォルダ内の全PLYファイル
files = glob.glob("models/*.ply")

offset_x = 0.0   # X方向のオフセット
spacing = 2.5    # 点群同士の間隔

for i, file in enumerate(files):
    # Open3Dで読み込み
    pcd = o3d.io.read_point_cloud(file)
    pts = np.asarray(pcd.points)

    # サンプリング（軽量化）
    max_points = 50000
    if len(pts) > max_points:
        idx = np.random.choice(len(pts), max_points, replace=False)
        pts = pts[idx]

    # カラー設定
    if len(pcd.colors) > 0:
        col = np.asarray(pcd.colors)
        if len(col) > max_points:
            col = col[idx]
    else:
        col = np.tile(np.array([0.2, 1.0, 0.2]), (pts.shape[0],1))

    # 点群の底面を0に合わせ、中心を平面中心に
    min_z = pts[:,2].min()
    pts[:,2] -= min_z  # 下を0に
    centroid = pts.mean(axis=0)
    pts -= centroid  # 中心を原点に
    pts += np.array([offset_x, 0, 0])  # X方向にオフセット

    alpha = 0.5
    # RGBA 
    rgba = np.hstack([col, np.full((pts.shape[0],1), alpha)])
    original_colors.append(rgba.copy())

    # GLScatterPlotItem
    item = gl.GLScatterPlotItem(pos=pts, color=rgba, size=2, pxMode=True)
    w.addItem(item)
    point_items.append(item)
    obb_meshes.append(None)
    # 中心点作成（選択用）
    center = pts.mean(axis=0)
    centers.append(center)

    sphere = gl.GLScatterPlotItem(pos=np.array([center]),
                                  color=(1,1,0,0.01), size=20)
    w.addItem(sphere)
    pick_spheres.append(sphere)

    # 次の点群用にX方向をオフセット
    offset_x += spacing

def mousePressEvent(ev):
    """
    global selected_index
    cam_pos = w.cameraPosition()
    min_dist = 999999
    nearest = None
    for i, c in enumerate(centers):
        d = np.linalg.norm(c - cam_pos)
        if d < min_dist:
            min_dist = d
            nearest = i
    selected_index = nearest
    print(f"Selected object: {selected_index}")

    # 元の色に戻す
    for j, item in enumerate(point_items):
        item.setData(color=original_colors[j])

    # 選択モデルは黄色
    sel = point_items[selected_index]
    pos = sel.pos.copy()
    yellow = np.tile(np.array([1.0,1.0,0.0,1.0]), (pos.shape[0],1))
    sel.setData(pos=pos, color=yellow)

w.mousePressEvent = mousePressEvent
"""
def select_object(index):
    global selected_index
    selected_index = index % len(point_items)  # ループ選択
    print(f"Selected object: {selected_index}")

    # 元の色に戻す
    #for j, item in enumerate(point_items):
    #    item.setData(pos=item.pos, color=original_colors[j])

    # 選択中は黄色に
    #sel = point_items[selected_index]
    #pos = sel.pos
    #yellow = np.tile(np.array([1.0, 1.0, 0.0, 1.0]), (pos.shape[0], 1))
    #sel.setData(pos=pos, color=yellow)


#キー
def keyPressEvent(ev):
    global selected_index
    if selected_index is None:
        return

    key = ev.key()

    if key == QtCore.Qt.Key_I:  # 次の物体
        select_object(selected_index + 1 if selected_index is not None else 0)
        return
    elif key == QtCore.Qt.Key_U:  # 前の物体
        select_object(selected_index - 1 if selected_index is not None else 0)
        return

    dx, dy, dz = 0,0,0
    # 移動
    if key == QtCore.Qt.Key_W: dy = 0.1
    if key == QtCore.Qt.Key_S: dy = -0.1
    if key == QtCore.Qt.Key_A: dx = -0.1
    if key == QtCore.Qt.Key_D: dx = 0.1
    if key == QtCore.Qt.Key_Q: dz = 0.1
    if key == QtCore.Qt.Key_E: dz = -0.1

    item = point_items[selected_index]
    sphere = pick_spheres[selected_index]
    item.translate(dx, dy, dz)
    sphere.translate(dx, dy, dz)
    centers[selected_index] += np.array([dx,dy,dz])

    # 90°回転
    shift_pressed = ev.modifiers() & QtCore.Qt.ShiftModifier
    if shift_pressed:
        angle = np.radians(10)  # 10度ずつ
    else:
        angle = np.pi / 2  # 90度ずつ

    #angle = np.pi/2  # 90度
    pos = item.pos.copy()
    # 点群の中心を回転軸に
    center = pos.mean(axis=0)

    if key == QtCore.Qt.Key_X:
        R = np.array([[1,0,0],[0,np.cos(angle),-np.sin(angle)],[0,np.sin(angle),np.cos(angle)]])
        pos = ((pos - center) @ R.T) + center
        item.setData(pos=pos, color=item.color)
    elif key == QtCore.Qt.Key_Y:
        R = np.array([[np.cos(angle),0,np.sin(angle)],[0,1,0],[-np.sin(angle),0,np.cos(angle)]])
        pos = ((pos - center) @ R.T) + center
        item.setData(pos=pos, color=item.color)
    elif key == QtCore.Qt.Key_Z:
        R = np.array([[np.cos(angle),-np.sin(angle),0],[np.sin(angle),np.cos(angle),0],[0,0,1]])
        pos = ((pos - center) @ R.T) + center
        item.setData(pos=pos, color=item.color)
    elif key == QtCore.Qt.Key_R:  # Z軸 +90
        R = np.array([[np.cos(angle),-np.sin(angle),0],[np.sin(angle),np.cos(angle),0],[0,0,1]])
        pos = ((pos - center) @ R.T) + center
        item.setData(pos=pos, color=item.color)
    elif key == QtCore.Qt.Key_F:  # Z軸 -90
        R = np.array([[np.cos(-angle),-np.sin(-angle),0],[np.sin(-angle),np.cos(-angle),0],[0,0,1]])
        pos = ((pos - center) @ R.T) + center
        item.setData(pos=pos, color=item.color)
    if key == QtCore.Qt.Key_N:  # 縮小
        scale = 0.9
        pos = (pos - centers[selected_index]) * scale + centers[selected_index]
        item.setData(pos=pos, color=item.color)
    elif key == QtCore.Qt.Key_M:  # 拡大
        scale = 1.1
        pos = (pos - centers[selected_index]) * scale + centers[selected_index]
        item.setData(pos=pos, color=item.color)

        print(f"Moved/Rotated object {selected_index}")

    elif key == QtCore.Qt.Key_O:
        print("OBB generating...")

    # すでに OBB があるなら一度削除
        if obb_meshes[selected_index] is not None:
            w.removeItem(obb_meshes[selected_index])
        obb_meshes[selected_index] = None

    # 点群取得
        item = point_items[selected_index]
        pts = item.pos

    # Open3D 用に変換
        pcd = o3d.geometry.PointCloud()
        pcd.points = o3d.utility.Vector3dVector(pts)

    # Open3D の OBB 計算（高速）
        obb = pcd.get_oriented_bounding_box()
        center = obb.center
        R = obb.R           # 3x3 回転行列
        extent = obb.extent # 各方向の長さ

    # ------------------------------
    # ワイヤーフレーム表示用の8頂点作成
    # ------------------------------
        ex, ey, ez = extent[0]/2, extent[1]/2, extent[2]/2

        local = np.array([
            [-ex,-ey,-ez],
            [ ex,-ey,-ez],
            [ ex, ey,-ez],
            [-ex, ey,-ez],
            [-ex,-ey, ez],
            [ ex,-ey, ez],
            [ ex, ey, ez],
            [-ex, ey, ez],
        ])

    # 回転 + 平行移動
        verts = (local @ R.T) + center

        edges = np.array([
            [0,1],[1,2],[2,3],[3,0],
            [4,5],[5,6],[6,7],[7,4],
            [0,4],[1,5],[2,6],[3,7]
        ])

    # pyqtgraph の GLLinePlotItem で描画
        lines = []
        for e in edges:
            p = verts[e]
            line = gl.GLLinePlotItem(
                pos=p,
                color=(1,0,0,1),
                width=2,
                antialias=True
            )
            w.addItem(line)
            lines.append(line)

        obb_meshes[selected_index] = lines
        print("OBB OK!")
        return
    
    elif key == QtCore.Qt.Key_P:
        if selected_index is not None:
            pos = point_items[selected_index].pos  # 現在の座標

        # Open3D へ変換
            pcd = o3d.geometry.PointCloud()
            pcd.points = o3d.utility.Vector3dVector(pos)

        # 保存名
            filename = f"saved_cloud_{selected_index}.ply"

        # 保存
            o3d.io.write_point_cloud(filename, pcd)
            print(f"Saved point cloud → {filename}")
        else:
            print("No object selected. Cannot save.")

    elif key == QtCore.Qt.Key_Delete or key == QtCore.Qt.Key_K:
        

        print(f"Deleting object {selected_index} ...")

        if selected_index is None:
            return 
        
        # --- 配列数保護 ---
        if selected_index is None or selected_index < 0 or selected_index >= len(point_items):
            print("No valid selected object.")
            return

        # ------------------------------
        # Scene から削除
        # ------------------------------
        try:
            w.removeItem(point_items[selected_index])
        except:
            pass

        try:
            w.removeItem(pick_spheres[selected_index])
        except:
            pass

        # ------------------------------
        # リストから削除
        # ------------------------------
        del point_items[selected_index]
        del pick_spheres[selected_index]
        del centers[selected_index]

        # ------------------------------
        # 新しい選択対象を決める
        # ------------------------------
        if len(point_items) == 0:
            print("All objects deleted.")
            selected_index = None
            return
        else:
            # 削除した位置のものを選択し直す
            if selected_index >= len(point_items):
                selected_index = len(point_items) - 1

            print(f"New selected object: {selected_index}")
            select_object(selected_index)

        return
    
    elif key == QtCore.Qt.Key_O:  # 選択中の OBB トグル
        toggle_obb_selected()

    

w.keyPressEvent = keyPressEvent


# 点群保存関数
def save_pointcloud(index, filename):
    if index is None:
        print("No selection")
        return
    pos = point_items[index].pos
    col = original_colors[index][:,:3]  # RGBのみ
    pcd = o3d.geometry.PointCloud()
    pcd.points = o3d.utility.Vector3dVector(pos)
    pcd.colors = o3d.utility.Vector3dVector(col)
    o3d.io.write_point_cloud(filename, pcd)
    print(f"Saved pointcloud {index} -> {filename}")


#OBB作成
def generate_obbs():
    global obb_meshes
    # 既存のOBB削除
    for mesh in obb_meshes:
        w.removeItem(mesh)
    obb_meshes.clear()

    for idx, item in enumerate(point_items):
        pts = item.pos
        max_points_obb = 5000
        if len(pts) > max_points_obb:
            idx = np.random.choice(len(pts), max_points_obb, replace=False)
            pts_sampled = pts[idx]
        else:
            pts_sampled = pts
        pcd = o3d.geometry.PointCloud()
        pcd.points = o3d.utility.Vector3dVector(pts_sampled)
        obb = pcd.get_oriented_bounding_box()
        obb.color = (1,0,0,0.5)

        # GLMeshItem作成
        box_vertices = np.asarray(obb.get_box_points())
        faces = np.array([[0,1,2],[0,2,3],[4,5,6],[4,6,7],
                          [0,1,5],[0,4,5],[2,3,7],[2,6,7],
                          [1,3,7],[1,5,7],[0,2,6],[0,4,6]])  # 簡易
        mesh = gl.GLMeshItem(vertexes=box_vertices, faces=faces,
                             faceColor=(1,0,0,0.3), smooth=False, drawEdges=True)
        w.addItem(mesh)
        obb_meshes.append(mesh)

btn_obb.clicked.connect(generate_obbs)

def toggle_obb_selected():
    """
    選択中の物体に対して OBB を表示/非表示する（軽量版）
    GLMeshItem を使い、ワイヤーフレームより描画負荷を軽くしています。
    """
    global obb_meshes, selected_index

    if selected_index is None or selected_index >= len(point_items):
        print("No valid selection")
        return

    # 既に OBB がある場合は削除して非表示
    if obb_meshes[selected_index] is not None:
        w.removeItem(obb_meshes[selected_index])
        obb_meshes[selected_index] = None
        print(f"OBB hidden for object {selected_index}")
        return

    # 選択中の点群を取得
    item = point_items[selected_index]
    pts = item.pos

    # 点が多すぎる場合はサンプリング
    max_points_obb = 5000
    if len(pts) > max_points_obb:
        idx = np.random.choice(len(pts), max_points_obb, replace=False)
        pts = pts[idx]

    # Open3D PointCloud に変換
    pcd = o3d.geometry.PointCloud()
    pcd.points = o3d.utility.Vector3dVector(pts)

    # OBB 計算
    obb = pcd.get_oriented_bounding_box()

    # GLMeshItem 用に頂点と面を取得
    box_vertices = np.asarray(obb.get_box_points())
    faces = np.array([
        [0,1,2],[0,2,3],[4,5,6],[4,6,7],
        [0,1,5],[0,4,5],[2,3,7],[2,6,7],
        [1,3,7],[1,5,7],[0,2,6],[0,4,6]
    ])

    # 半透明メッシュとして追加
    mesh = gl.GLMeshItem(
        vertexes=box_vertices,
        faces=faces,
        faceColor=(1,0,0,0.2),  # 赤・半透明
        smooth=False,
        drawEdges=True,
        edgeColor=(1,0,0,0.5)
    )
    w.addItem(mesh)
    obb_meshes[selected_index] = mesh

    print(f"OBB displayed for object {selected_index}")


if len(point_items) > 0:
    select_object(0)

QtWidgets.QApplication.instance().exec_()
