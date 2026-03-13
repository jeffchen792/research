import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from scipy.interpolate import make_interp_spline

# ---------------------------------------------------------
# [參數設定區]
# ---------------------------------------------------------
E_mono_PBE = -453.00603164 
E_mono_DeepMD = -453.036

# 設定旋轉要抓取哪一個距離的 batch (例如 index 5 對應 3.4A)
target_batch_index = 5 
# ---------------------------------------------------------

# 全域字體設定 (維持原樣)
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial']

def parse_energies(filename):
    energies = []
    try:
        with open(filename, 'r') as f:
            for line in f:
                parts = line.split()
                if len(parts) >= 2:
                    # 嘗試過濾掉非數字的行
                    try: 
                        if parts[0].isdigit() or parts[1].replace('.','',1).isdigit():
                            energies.append(float(parts[1]))
                    except: continue
    except FileNotFoundError:
        print(f"錯誤：找不到檔案 {filename}")
        return []
    return energies

# 1. 讀取數據
pbe_energies = parse_energies('F_all_dft_energy.txt')
deepmd_energies = parse_energies('F_all_deepmd_energy.txt')

# =========================================================
# [核心邏輯 1: 自動適應數據長度 (解決 192 點問題)]
# =========================================================
# 假設每個距離掃描包含 12 個角度 (0~55度)
points_per_batch = 12

# 自動計算有多少個距離點 (例如 192 / 12 = 16)
num_batches_pbe = len(pbe_energies) // points_per_batch
num_batches_dp = len(deepmd_energies) // points_per_batch
num_batches = min(num_batches_pbe, num_batches_dp)

print(f"偵測到數據批次數: {num_batches} (預期距離點數量)")

# 自動生成距離列表 (假設起始 2.15, 步長 0.25)
# 如果你的步長或起始點改變，請在此修改
dist_start = 2.15
dist_step = 0.25
distances = [dist_start + i * dist_step for i in range(num_batches)]

# =========================================================
# [核心邏輯 2: 準備兩組數據]
# =========================================================

# --- 數據組 A: 距離變化的能量 (取每組的第一個點 theta=0) ---
pbe_dist_E = []
deepmd_dist_E = []

for i in range(num_batches):
    idx = i * points_per_batch
    pbe_dist_E.append(pbe_energies[idx])
    deepmd_dist_E.append(deepmd_energies[idx])

# 計算 Binding Energy (Distance)
pbe_dist_binding = [e - 2 * E_mono_PBE for e in pbe_dist_E]
deepmd_dist_binding = [e - 2 * E_mono_DeepMD for e in deepmd_dist_E]

# --- 數據組 B: 旋轉變化的能量 (取特定 Batch) ---
start_idx = target_batch_index * points_per_batch
end_idx = (target_batch_index + 1) * points_per_batch

pbe_rot_E = pbe_energies[start_idx : end_idx]
deepmd_rot_E = deepmd_energies[start_idx : end_idx]

# 計算 Binding Energy (Rotation)
pbe_rot_binding = [e - 2 * E_mono_PBE for e in pbe_rot_E]
deepmd_rot_binding = [e - 2 * E_mono_DeepMD for e in deepmd_rot_E]
angles = np.array([i * 5 for i in range(points_per_batch)])

# =========================================================
# [核心邏輯 3: 雙軸繪圖 (Dual X, Dual Y)]
# =========================================================
fig, ax1 = plt.subplots(figsize=(12, 9))

# --- 設定第二套軸系統 (這一步很關鍵) ---
# ax1: 下 X (距離), 左 Y (距離能量)
# ax2: 右 Y (旋轉能量), 共用 ax1 的 X (這不是我們要在旋轉用的)
# ax3: 上 X (角度), 共用 ax2 的 Y (這才是旋轉用的!)
ax2 = ax1.twinx()
ax3 = ax2.twiny()

# --- 繪圖 1: 距離 (Distance) -> 使用 ax1 (藍/青色系) ---
# DFT (點)
l1, = ax1.plot(distances, pbe_dist_binding, 'o', color='navy', markersize=10, label='DFT (Distance)', zorder=5)

# DeepMD (線 - 平滑化)
distances_np = np.array(distances)
dist_smooth_x = np.linspace(distances_np.min(), distances_np.max(), 300)
try:
    spl_dist = make_interp_spline(distances_np, deepmd_dist_binding, k=3)
    dist_smooth_y = spl_dist(dist_smooth_x)
except:
    dist_smooth_y = deepmd_dist_binding
    dist_smooth_x = distances_np

l2, = ax1.plot(dist_smooth_x, dist_smooth_y, '-', color='deepskyblue', linewidth=3, label='DeepMD (Distance)', zorder=4)

# --- 繪圖 2: 旋轉 (Rotation) -> 使用 ax3 (紅/橘色系) ---
# DFT (點)
l3, = ax3.plot(angles, pbe_rot_binding, 's', color='darkred', markersize=10, label='DFT (Rotation)', zorder=5)

# DeepMD (線 - 平滑化)
angles_smooth = np.linspace(angles.min(), angles.max(), 300)
try:
    spl_rot = make_interp_spline(angles, deepmd_rot_binding, k=3)
    rot_smooth_y = spl_rot(angles_smooth)
except:
    rot_smooth_y = deepmd_rot_binding
    angles_smooth = angles

l4, = ax3.plot(angles_smooth, rot_smooth_y, '-', color='orange', linewidth=3, label='DeepMD (Rotation)', zorder=4)

# =========================================================
# [排版與標籤設定]
# =========================================================

# --- 左下軸 (Distance) ---
ax1.set_xlabel(r'Interlayer Distance ($\AA$)', fontsize=20, fontweight='bold', labelpad=10, color='navy')
ax1.set_ylabel('Interlayer Energy (eV)', fontsize=20, fontweight='bold', labelpad=10, color='navy')
ax1.tick_params(axis='x', colors='navy', labelsize=16, width=2)
ax1.tick_params(axis='y', colors='navy', labelsize=16, width=2)
# 設定左 Y 軸範圍 (視需要調整)
ax1.set_ylim(-5, 15) 

# --- 右上軸 (Rotation) ---
ax3.set_xlabel(r'Rotation Angle ($^\circ$)', fontsize=20, fontweight='bold', labelpad=10, color='darkred')
ax2.set_ylabel('Rotation Energy (eV)', fontsize=20, fontweight='bold', labelpad=20, color='darkred', rotation=270)
ax3.tick_params(axis='x', colors='darkred', labelsize=16, width=2)
ax2.tick_params(axis='y', colors='darkred', labelsize=16, width=2)
# 設定右 Y 軸範圍 (讓旋轉曲線在圖中位置適中，不要跟距離曲線完全重疊)
ax2.set_ylim(-4, -1.0) 

# --- 標題 ---
plt.title(r'6F-HBC e2a_8', fontsize=24, fontweight='bold', pad=30)

# --- 合併圖例 ---
# 收集所有線條物件
lines = [l1, l2, l3, l4]
labels = [l.get_label() for l in lines]
# 放在圖表內部合適的位置，或者上方
ax1.legend(lines, labels, loc='upper center', fontsize=14, ncol=2, frameon=True, shadow=True)

# 網格 (只畫 ax1 的即可，不然會太亂)
ax1.grid(True, linestyle='--', alpha=0.4)

plt.tight_layout()
plt.savefig('F_Dual_Axis_Compare.png', dpi=300)
print("✅ 成功繪製雙軸圖表: F_Dual_Axis_Compare.png")
plt.show()