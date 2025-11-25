import cv2
import numpy as np

# PNG 深度マップを読み込む
depth_png = cv2.imread("depth/100.png", cv2.IMREAD_UNCHANGED)  # 元の値をそのまま取得
if depth_png is None:
    raise FileNotFoundError("深度画像が見つかりません")

# もし8bit PNGの場合は float に変換してスケール調整が必要
depth_rel = depth_png.astype(np.float32)

# 16bit PNGの場合、値を直接使うか正規化する
# depth_rel = depth_png.astype(np.float32) / 65535.0  # 例: 0~1に正規化

print(depth_rel.shape, depth_rel.dtype)
