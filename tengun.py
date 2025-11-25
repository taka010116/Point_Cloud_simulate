import argparse

import cv2
import torch

import open3d as o3d

import PIL
import exifread

import numpy as np


def create_intrinsic(image_path, default_focal_length=35., sensor_width=36):
    image = PIL.Image.open(image_path)
    img_width, img_height = image.size
    max_side = max(img_width, img_height)
    min_side = min(img_width, img_height)
    with open(image_path, 'rb') as f:
        tags = exifread.process_file(f, details=False)
    if 'EXIF FocalLengthIn35mmFilm' in tags:
        focal_length = tags['EXIF FocalLengthIn35mmFilm'].values[0]
    else:
        print('Could not determine focal length; defaulting to 35.')
        focal_length = default_focal_length
    fx = focal_length * max_side / sensor_width
    # For pinhole cameras fx and fy will be the same.
    fy = fx
    cx = max_side / 2.
    cy = min_side / 2.
    return o3d.camera.PinholeCameraIntrinsic(max_side, min_side, fx, fy, cx, cy)


def main():
    parser = argparse.ArgumentParser(description='Converts a single image into a point cloud.')
    parser.add_argument('--input_file',
                        help='The image to generate a point cloud from.')
    parser.add_argument('--max_depth',
                        help='The maximum depth of the resulting point cloud as a percentage of the maximum depth.',
                        type=float,
                        default=0.25)
    parser.add_argument('--rotate',
                        action='store_true',
                        help='Indicates that the model should rotate when displayed.')
    parser.add_argument('--model',
                        help='The model to use to estimate depth.',
                        choices=['DPT_Large', 'DPT_Hybrid', 'MiDaS_small'],
                        default='DPT_Large')
    args = parser.parse_args()

    midas = torch.hub.load('intel-isl/MiDaS', args.model)

    device = torch.device('cuda') if torch.cuda.is_available() else torch.device('cpu')
    midas.to(device)
    midas.eval()

    midas_transforms = torch.hub.load('intel-isl/MiDaS', 'transforms')
    
    if args.model == 'DPT_Large' or args.model == 'DPT_Hybrid':
        transform = midas_transforms.dpt_transform
    else:
        transform = midas_transforms.small_transform

    filename = args.input_file

    img = cv2.imread(filename)
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    input_batch = transform(img).to(device)

    with torch.no_grad():
        prediction = midas(input_batch)

        prediction = torch.nn.functional.interpolate(
            prediction.unsqueeze(1),
            size=img.shape[:2],
            mode='bicubic',
            align_corners=False,
        ).squeeze()

    depth = prediction.cpu().numpy()

    intrinsic = create_intrinsic(filename)

    focal = intrinsic.intrinsic_matrix[0, 0]
    depth = focal / depth

    max_depth = args.max_depth * depth.max()
    depth[depth >= max_depth] = np.inf

    color = o3d.io.read_image(filename)
    depth = o3d.geometry.Image(depth)

    rgbd = o3d.geometry.RGBDImage.create_from_color_and_depth(color, depth, convert_rgb_to_intensity=False)
    pcd = o3d.geometry.PointCloud.create_from_rgbd_image(rgbd, intrinsic)

    # Flip the point cloud the right way up.
    pcd.transform([[-1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, 0], [0, 0, 0, 1]])

    vis = o3d.visualization.Visualizer()
    vis.create_window()

    def rotate_view(v):
        ctr = v.get_view_control()
        ctr.rotate(1, 0.0)
        return False

    vis.add_geometry(pcd)
    if args.rotate:
        vis.register_animation_callback(rotate_view)
    vis.run()

    # 保存先フォルダを指定
    output_folder = "tengun"
    import os
    os.makedirs(output_folder, exist_ok=True)  # フォルダがなければ作成

    # 保存ファイル名
    base_name = os.path.splitext(os.path.basename(filename))[0]
    output_file = os.path.join(output_folder, f"{base_name}.ply")

    # 点群を保存
    o3d.io.write_point_cloud(output_file, pcd)
    print(f"Point cloud saved to {output_file}")

    vis.destroy_window()


if __name__ == '__main__':
    main()


