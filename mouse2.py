import open3d as o3d
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Button
import os

os.makedirs("models", exist_ok=True)

# 点群読み込み
pcd = o3d.io.read_point_cloud("tengun/cleanSan.ply")
points = np.asarray(pcd.points)
colors = np.asarray(pcd.colors)




# Open3Dで視点調整
vis = o3d.visualization.Visualizer()
vis.create_window(window_name='Adjust View')
vis.add_geometry(pcd)
vis.run()
ctr = vis.get_view_control()
param = ctr.convert_to_pinhole_camera_parameters()
extrinsic = param.extrinsic
intrinsic = param.intrinsic
vis.destroy_window()

# 3D→2D投影
points_h = np.hstack((points, np.ones((points.shape[0],1))))
points_cam = (extrinsic @ points_h.T).T[:,:3]
fx, fy = intrinsic.get_focal_length()
cx, cy = intrinsic.get_principal_point()
u = points_cam[:,0]*fx/points_cam[:,2] + cx
v = points_cam[:,1]*fy/points_cam[:,2] + cy
proj_points = np.vstack([u,v]).T

# 選択用
all_selected_indices = []
current_shape = ['rectangle']  # デフォルト
triangle_points = []
start_pos = None

fig, ax = plt.subplots()
sc = ax.scatter(proj_points[:,0], proj_points[:,1], c=colors, s=1)
ax.set_title("Press R: Rectangle, C: Circle, T: Triangle")

start_pos = None
triangle_points = []

def select_rectangle(p1, p2):
    x1, y1 = p1
    x2, y2 = p2
    xmin, xmax = sorted([x1,x2])
    ymin, ymax = sorted([y1,y2])
    indices = np.where(
        (proj_points[:,0]>=xmin)&(proj_points[:,0]<=xmax)&
        (proj_points[:,1]>=ymin)&(proj_points[:,1]<=ymax)
    )[0]
    return indices

def select_circle(center, radius):
    dx = proj_points[:,0] - center[0]
    dy = proj_points[:,1] - center[1]
    indices = np.where(dx**2 + dy**2 <= radius**2)[0]
    return indices

def select_triangle(p1, p2, p3):
    def inside_triangle(pt):
        x, y = pt
        x1, y1 = p1
        x2, y2 = p2
        x3, y3 = p3
        detT = (y2 - y3)*(x1 - x3) + (x3 - x2)*(y1 - y3)
        a = ((y2 - y3)*(x - x3) + (x3 - x2)*(y - y3))/detT
        b = ((y3 - y1)*(x - x3) + (x1 - x3)*(y - y3))/detT
        c = 1 - a - b
        return a>=0 and b>=0 and c>=0
    indices = [i for i, pt in enumerate(proj_points) if inside_triangle(pt)]
    return np.array(indices)

def on_press(event):
    global start_pos, triangle_points
    if event.inaxes != ax:
        return
    start_pos = (event.xdata, event.ydata)
    if current_shape[0]=='triangle':
        triangle_points.append((event.xdata, event.ydata))
        if len(triangle_points)==3:
            indices = select_triangle(*triangle_points)
            all_selected_indices.extend(indices)
            triangle_points = []
            print(f"{len(indices)} points selected in triangle")
            update_plot()

def on_release(event):
    global start_pos
    if event.inaxes != ax or start_pos is None:
        return
    end_pos = (event.xdata, event.ydata)
    if current_shape[0]=='rectangle':
        indices = select_rectangle(start_pos, end_pos)
        all_selected_indices.extend(indices)
        print(f"{len(indices)} points selected in rectangle")
        update_plot()
    elif current_shape[0]=='circle':
        x0, y0 = start_pos
        x1, y1 = end_pos
        radius = np.sqrt((x1-x0)**2 + (y1-y0)**2)
        indices = select_circle(start_pos, radius)
        all_selected_indices.extend(indices)
        print(f"{len(indices)} points selected in circle")
        update_plot()
    start_pos = None

def update_plot():
    unique_indices = np.unique(all_selected_indices)
    sc.set_facecolor('gray')
    sc.set_sizes([1]*len(proj_points))
    sc.set_edgecolor('none')
    sc.set_array(None)
    sc.set_offsets(proj_points)
    sc.set_facecolor(colors)
    fig.canvas.draw_idle()

def on_key(event):
    if event.key=='r':
        current_shape[0]='rectangle'
        print("Shape: Rectangle")
    elif event.key=='c':
        current_shape[0]='circle'
        print("Shape: Circle")
    elif event.key=='t':
        current_shape[0]='triangle'
        print("Shape: Triangle")

fig.canvas.mpl_connect('button_press_event', on_press)
fig.canvas.mpl_connect('button_release_event', on_release)
fig.canvas.mpl_connect('key_press_event', on_key)

plt.show()

# 選択点表示
all_selected_indices = np.unique(all_selected_indices)
if len(all_selected_indices)>0:
    selected_points = points[all_selected_indices]
    selected_colors = colors[all_selected_indices]
    pcd_selected = o3d.geometry.PointCloud()
    pcd_selected.points = o3d.utility.Vector3dVector(selected_points)
    pcd_selected.colors = o3d.utility.Vector3dVector(selected_colors)
    #OBB
    #obb = pcd_selected.get_oriented_bounding_box()
    #obb.color = (1, 0, 0)  # 赤で描画
    #obb_lines = o3d.geometry.LineSet.create_from_oriented_bounding_box(obb)

    pcd_selected = o3d.geometry.PointCloud()
    pcd_selected.points = o3d.utility.Vector3dVector(selected_points)
    pcd_selected.colors = o3d.utility.Vector3dVector(selected_colors)
    o3d.visualization.draw_geometries([pcd_selected], window_name='Selected Points')
    filename = f"models/obj2.ply"
    o3d.io.write_point_cloud(filename, pcd_selected)
    o3d.visualization.draw_geometries([pcd_selected, obb_lines], window_name=f"Object {3} with OBB")
    print(f"Saved object {+1} with {len(all_selected_indices)} points to {filename}")
else:
    print("点が選択されませんでした。")
