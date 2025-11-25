import open3d as o3d
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
import matplotlib.pyplot as plt

# -----------------------------
# 1. 点群読み込み・ダウンサンプリング
# -----------------------------
pcd = o3d.io.read_point_cloud("tengun/output_dbscan_clean.ply")
print("Original points:", np.asarray(pcd.points).shape[0])

# Voxel ダウンサンプリング
voxel_size = 0.01
pcd = pcd.voxel_down_sample(voxel_size)
points = np.asarray(pcd.points)
print("Downsampled points:", points.shape[0])

# -----------------------------
# 2. 簡易 PointNet モデル（CPU向け）
# -----------------------------
class SimplePointNet(nn.Module):
    def __init__(self, num_classes=4):
        super().__init__()
        self.fc1 = nn.Linear(3, 64)
        self.fc2 = nn.Linear(64, 128)
        self.fc3 = nn.Linear(128, 256)
        self.fc4 = nn.Linear(256, 128)
        self.fc5 = nn.Linear(128, num_classes)

    def forward(self, x):
        # x: (B, N, 3)
        x = F.relu(self.fc1(x))
        x = F.relu(self.fc2(x))
        x = F.relu(self.fc3(x))
        x = F.relu(self.fc4(x))
        x = self.fc5(x)
        return x

device = torch.device("cpu")
num_classes = 4  # ラベル数
model = SimplePointNet(num_classes=num_classes).to(device)
model.eval()

# -----------------------------
# 3. CPUで推論（擬似ラベル付与）
# -----------------------------
with torch.no_grad():
    pts_tensor = torch.tensor(points, dtype=torch.float32).unsqueeze(0).to(device)  # (1, N, 3)
    logits = model(pts_tensor)  # (1, N, num_classes)
    labels = logits.argmax(dim=2).squeeze(0).cpu().numpy()

print("Predicted labels shape:", labels.shape)

# -----------------------------
# 4. Open3D で色付け・描画
# -----------------------------
import open3d as o3d
import matplotlib.pyplot as plt
import numpy as np

# points と labels が既にある前提
# 例: points = np.asarray(pcd.points), labels = predicted_labels

# カラーマップ
num_classes = labels.max() + 1
colors = plt.get_cmap("tab20")(labels / (num_classes - 1))
colors[labels < 0] = 0  # ノイズは黒

# Open3D 点群作成
pcd = o3d.geometry.PointCloud()
pcd.points = o3d.utility.Vector3dVector(points)
pcd.colors = o3d.utility.Vector3dVector(colors[:, :3])

# カメラ設定
vis = o3d.visualization.Visualizer()
vis.create_window(visible=False)  # ← ウィンドウを非表示
vis.add_geometry(pcd)

ctr = vis.get_view_control()
ctr.set_front([0.0, 0.0, -1.0])
ctr.set_lookat(pcd.get_center())
ctr.set_up([0, -1, 0])
ctr.set_zoom(0.5)

# レンダリングして画像保存
vis.poll_events()
vis.update_renderer()
vis.capture_screen_image("segmented_pointcloud.png")
vis.destroy_window()

print("画像として保存しました: segmented_pointcloud.png")
