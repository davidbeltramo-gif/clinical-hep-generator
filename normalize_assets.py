import os
from PIL import Image, ImageChops

BRAIN = r"C:\Users\david\.gemini\antigravity\brain\ed488d37-b222-4393-813d-a446ec2741ef"
OUT_DIR = r"C:\Users\david\.gemini\antigravity\scratch\patient-hep\assets"
os.makedirs(OUT_DIR, exist_ok=True)

MAPPING = {
    "ex00_monkey_bar_hang.png": "dead_hang_neutral_grip_monkey_bars_v3_1797275760840.jpg",
    "ex01_pvc_dislocate.png": "pvc_shoulder_pass_through_wide_1797274084379.jpg",
    "ex02_band_er_towel.png": "er_towel_roll_hip_anchor_v1_1797274854802.jpg",
    "ex03_band_ir_towel.png": "shoulder_ir_towel_mid_anchor_v3_1797272477817.jpg",
    "ex04_pnf_extension.png": "pnf_d2_diagonal_extension_v3_1797270305222.jpg",
    "ex05_front_plank.png": "front_plank_posterior_pelvic_tilt_v2_1797272484754.jpg",
    "ex06_side_plank.png": "side_plank_static_and_reach_through_1797272436952.jpg",
    "ex07_supine_plank.png": "supine_plank_on_elbows_v3_1797270503540.jpg",
    "ex08_oh_press.png": "single_arm_overhead_press_neutral_hammer_tucked_elbow_1797274850026.jpg",
    "ex09_trx_rows.png": "trx_rows_progression_v3_1797270412361.jpg",
    "ex10_plate_carry.png": "unilateral_weight_plate_carry_gap_v2_1797270234742.jpg",
}

TARGET_W, TARGET_H = 960, 720
PAD_X, PAD_Y = 48, 36  # crisp uniform ~5% studio margin

for dst_name, src_name in MAPPING.items():
    src_path = os.path.join(BRAIN, src_name)
    img = Image.open(src_path).convert("RGB")
    # Convert to crisp greyscale-tinted RGB (pure neutral monochrome, eliminates any JPEG warmth)
    gray = img.convert("L")
    # Whiten near-white background (> 244 -> 255) for pure studio #FFFFFF print output
    gray = gray.point(lambda p: 255 if p > 244 else p)
    # Tight bounding box of ink content
    inv = gray.point(lambda p: 255 - p)
    bbox = inv.getbbox()
    if bbox:
        cropped = gray.crop(bbox)
    else:
        cropped = gray

    avail_w = TARGET_W - 2 * PAD_X
    avail_h = TARGET_H - 2 * PAD_Y
    scale = min(avail_w / cropped.width, avail_h / cropped.height)
    new_w = max(1, int(round(cropped.width * scale)))
    new_h = max(1, int(round(cropped.height * scale)))
    resized = cropped.resize((new_w, new_h), Image.Resampling.LANCZOS)

    canvas = Image.new("L", (TARGET_W, TARGET_H), 255)
    off_x = (TARGET_W - new_w) // 2
    off_y = (TARGET_H - new_h) // 2
    canvas.paste(resized, (off_x, off_y))

    rgb_out = canvas.convert("RGB")
    dst_path = os.path.join(OUT_DIR, dst_name)
    rgb_out.save(dst_path, format="PNG", optimize=True)
    # Also save compact JPEG for lean single-file HTML data-URI embedding
    jpg_path = dst_path.replace(".png", ".jpg")
    rgb_out.save(jpg_path, format="JPEG", quality=92, optimize=True)
    print(f"OK {dst_name}: png={os.path.getsize(dst_path)//1024}KB jpg={os.path.getsize(jpg_path)//1024}KB")
