import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from scipy.interpolate import make_interp_spline

# ---------------------------------------------------------
# [參數設定區] - 請注意修改能量值！
# ---------------------------------------------------------
# [重要] 這裡是 Cl 的單原子能量，請填入你計算 Cl 系統時的數值

E_mono_PBE = -443.06561925 
E_mono_DeepMD = -443.12929
# 設定旋轉要抓取哪一個距離的 batch (例如 index 5 對應 3.4A)
target_batch_index = 5 
# ---------------------------------------------------------

# 全域字體設定
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial']

def parse_energies(filename):
    energies = []
    try:
        with open(filename, 'r') as f:
            for line in f:
                parts = line.split()
                if len(parts) >= 2:
                    try: 
                        if parts[0].isdigit() or parts[1].replace('.','',1).isdigit():
                            energies.append(float(parts[1]))
                    except: continue
    except FileNotFoundError:
        print(f"錯誤：找不到檔案 {filename}")
        return []
    return energies

# 1. 讀取數據 (已改為 Cl)
pbe_energies = parse_energies('Cl_all_dft_energy.txt')
deepmd_energies = parse_energies('Cl_all_deepmd_energy.txt')

# =========================================================
# [核心邏輯 1: 自動適應數據長度]
# =========================================================
points_per_batch = 12
num_batches_pbe = len(pbe_energies) // points_per_batch
num_batches_dp = len(deepmd_energies) // points_per_batch
num_batches = min(num_batches_pbe, num_batches_dp)

print(f"偵測到數據批次數: {num_batches} (預期距離點數量)")

# 自動生成距離列表 (假設起始 2.15, 步長 0.25)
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
# [新增步驟: 匯出 CSV 報表] (這裡是你找回的部分)
# =========================================================

# 1. 匯出距離掃描數據 (Distance Scan CSV)
df_dist = pd.DataFrame({
    'Distance_A': distances,
    'DFT_Energy_eV': pbe_dist_binding,
    'DeepMD_Energy_eV': deepmd_dist_binding
})
df_dist.to_csv('Cl_Distance_Comparison.csv', index=False)
print("✅ 已匯出: Cl_Distance_Comparison.csv")

# 2. 匯出旋轉掃描數據 (Rotation Scan CSV)
df_rot = pd.DataFrame({
    'Angle_Degree': angles,
    'DFT_Energy_eV': pbe_rot_binding,
    'DeepMD_Energy_eV': deepmd_rot_binding
})
df_rot.to_csv('Cl_Rotation_Comparison.csv', index=False)
print("✅ 已匯出: Cl_Rotation_Comparison.csv")

# =========================================================
# [核心邏輯 3: 雙軸繪圖]
# =========================================================
fig, ax1 = plt.subplots(figsize=(12, 9))

ax2 = ax1.twinx()
ax3 = ax2.twiny()

# --- 繪圖 1: 距離 (Distance) ---
l1, = ax1.plot(distances, pbe_dist_binding, 'o', color='navy', markersize=10, label='DFT (Distance)', zorder=5)

distances_np = np.array(distances)
dist_smooth_x = np.linspace(distances_np.min(), distances_np.max(), 300)
try:
    spl_dist = make_interp_spline(distances_np, deepmd_dist_binding, k=3)
    dist_smooth_y = spl_dist(dist_smooth_x)
except:
    dist_smooth_y = deepmd_dist_binding
    dist_smooth_x = distances_np

l2, = ax1.plot(dist_smooth_x, dist_smooth_y, '-', color='deepskyblue', linewidth=3, label='DeepMD (Distance)', zorder=4)

# --- 繪圖 2: 旋轉 (Rotation) ---
l3, = ax3.plot(angles, pbe_rot_binding, 's', color='darkred', markersize=10, label='DFT (Rotation)', zorder=5)

angles_smooth = np.linspace(angles.min(), angles.max(), 300)
try:
    spl_rot = make_interp_spline(angles, deepmd_rot_binding, k=3)
    rot_smooth_y = spl_rot(angles_smooth)
except:
    rot_smooth_y = deepmd_rot_binding
    angles_smooth = angles

l4, = ax3.plot(angles_smooth, rot_smooth_y, '-', color='orange', linewidth=3, label='DeepMD (Rotation)', zorder=4)

# =========================================================
# [排版與標籤設定] (已改為 Cl 標題)
# =========================================================

# 左下軸 (Distance)
ax1.set_xlabel(r'Interlayer Distance ($\AA$)', fontsize=20, fontweight='bold', labelpad=10, color='navy')
ax1.set_ylabel('Interlayer Energy (eV)', fontsize=20, fontweight='bold', labelpad=10, color='navy')
ax1.tick_params(axis='x', colors='navy', labelsize=16, width=2)
ax1.tick_params(axis='y', colors='navy', labelsize=16, width=2)
ax1.set_ylim(-5, 15) 

# 右上軸 (Rotation)
ax3.set_xlabel(r'Rotation Angle ($^\circ$)', fontsize=20, fontweight='bold', labelpad=10, color='darkred')
ax2.set_ylabel('Rotation Energy (eV)', fontsize=20, fontweight='bold', labelpad=20, color='darkred', rotation=270)
ax3.tick_params(axis='x', colors='darkred', labelsize=16, width=2)
ax2.tick_params(axis='y', colors='darkred', labelsize=16, width=2)
ax2.set_ylim(-6, -2.5) 

# 標題 (已更新)
plt.title(r'6Cl-HBC e2a_8', fontsize=24, fontweight='bold', pad=30)

# 合併圖例
lines = [l1, l2, l3, l4]
labels = [l.get_label() for l in lines]
ax1.legend(lines, labels, loc='upper center', fontsize=14, ncol=2, frameon=True, shadow=True)

ax1.grid(True, linestyle='--', alpha=0.4)

plt.tight_layout()
plt.savefig('Cl_Dual_Axis_Compare.png', dpi=300)
print("✅ 成功繪製雙軸圖表: Cl_Dual_Axis_Compare.png")
plt.show()