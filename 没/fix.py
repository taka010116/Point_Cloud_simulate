import cv2
import numpy as np
import argparse
import os
import glob

def convert_color_depth_to_16bit_grayscale(input_path, output_path):
    # MiDaSのカラー深度画像を読み込む
    color_depth = cv2.imread(input_path, cv2.IMREAD_COLOR)  # BGR形式

    if color_depth is None:
        print(f"画像が読み込めませんでした: {input_path}")
        return False

    # 3チャンネルをグレースケールに変換
    gray_depth = cv2.cvtColor(color_depth, cv2.COLOR_BGR2GRAY)

    # 0~255 を 0~65535 にスケールアップ
    depth_16bit = (gray_depth.astype(np.uint16) * 256)

    # 出力先のディレクトリがなければ作成
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # 16bit PNGとして保存
    cv2.imwrite(output_path, depth_16bit)
    print(f"✅ 保存しました: {output_path}")
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Convert all MiDaS color depth images in a folder to 16-bit grayscale PNGs")
    parser.add_argument("input_folder", help="入力フォルダ (MiDaS出力のカラー深度PNG群)")
    parser.add_argument("output_folder", help="出力先フォルダ (例: depth)")

    args = parser.parse_args()

    # 入力フォルダから画像一覧を取得（png, jpg, jpeg対応）
    input_images = sorted(
        glob.glob(os.path.join(args.input_folder, "*.png")) +
        glob.glob(os.path.join(args.input_folder, "*.jpg")) +
        glob.glob(os.path.join(args.input_folder, "*.jpeg"))
    )

    if not input_images:
        print("⚠ 入力フォルダに画像が見つかりませんでした。")
        exit(1)

    # 出力フォルダ作成
    os.makedirs(args.output_folder, exist_ok=True)

    # 100.png, 101.png, ... の形式で保存
    start_index = 100
    for i, img_path in enumerate(input_images):
        filename = f"{start_index + i}.png"
        output_path = os.path.join(args.output_folder, filename)
        convert_color_depth_to_16bit_grayscale(img_path, output_path)

    print("🎉 全画像の変換が完了しました！")
