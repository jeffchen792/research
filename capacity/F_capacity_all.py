import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.cm as cm
import matplotlib # 引入這個是為了使用新的 colormaps API
import numpy as np

plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial']

# ---------------------------------------------------------
# [Station 1: 讀取數據]
# ---------------------------------------------------------
filename = "F_all_gcmc_data.txt"

try:
    df_raw = pd.read_csv(filename, sep=r'\s+', header=None, names=range(7), on_bad_lines='skip')
    df = pd.DataFrame()
    df['Loop'] = pd.to_numeric(df_raw[0], errors='coerce')
    df['Capacity'] = pd.to_numeric(df_raw[3], errors='coerce')
    df['Mu'] = pd.to_numeric(df_raw[5], errors='coerce')
    df.dropna(inplace=True)
except FileNotFoundError:
    print("❌ 找不到檔案")
    exit()

# ---------------------------------------------------------
# [Station 2: 時序焊接與分段]
# ---------------------------------------------------------
unique_mus = sorted(df['Mu'].unique())
segments = [] 

current_loop_offset = 0

for mu in unique_mus:
    sub_df = df[df['Mu'] == mu].sort_values(by='Loop')
    n_points = len(sub_df)
    
    if n_points == 0: continue

    shifted_loops = np.arange(1, n_points + 1) + current_loop_offset
    
    segments.append({
        'x': shifted_loops,
        'y': sub_df['Capacity'].values,
        'mu': mu,
        'start_idx': current_loop_offset
    })
    
    current_loop_offset += n_points

# ---------------------------------------------------------
# [Station 3: 美學繪圖 (修正版)]
# ---------------------------------------------------------
plt.figure(figsize=(8, 6)) 

# [修正 1: 設備升級] 使用新的 Colormap API
# 舊寫法: colormap = cm.get_cmap('plasma', len(segments))
# 新寫法: 呼叫 plasma 色票，並重新採樣(resampled)出 N 個顏色
try:
    colormap = matplotlib.colormaps['plasma'].resampled(len(segments))
except AttributeError:
    # 如果你的 matplotlib 版本其實沒那麼新，這行是備用方案
    colormap = cm.get_cmap('plasma', len(segments))

# 一段一段畫上去
for i, seg in enumerate(segments):
    color = colormap(i) 
    
    # 畫線
    plt.plot(seg['x'], seg['y'], color=color, linewidth=1.5, alpha=0.9)
    
    # 連接線
    if i > 0:
        prev_seg = segments[i-1]
        plt.plot([prev_seg['x'][-1], seg['x'][0]], 
                 [prev_seg['y'][-1], seg['y'][0]], 
                 color=color, linewidth=1.5, alpha=0.9)

    # 畫垂直分隔線
    if i < len(segments) - 1:
        plt.axvline(x=seg['x'][-1], color='gray', linestyle=':', alpha=0.3)

# 標記 Collapse 點 (範例)
target_mu = -0.2
# 這裡你需要自己把之前的找點邏輯放回來，不然圖上不會有紅叉叉
# 我先留個位置給你

# 設定 Colorbar
sm = plt.cm.ScalarMappable(cmap=colormap, norm=plt.Normalize(vmin=min(unique_mus), vmax=max(unique_mus)))
sm.set_array([])

# [修正 2: 明確指定宿主] 
# 告訴 colorbar：「請偷走當前座標軸 (plt.gca()) 的空間來放你自己」
# gca = Get Current Axes
cbar = plt.colorbar(sm, ax=plt.gca(), pad=0.02)
cbar.set_label(r'Chemical Potential ($\mu$)', fontsize=14, fontweight='bold')

#plt.title('6F-HBC Capacity v.s loop', fontsize=18, fontweight='bold', pad=15)
plt.xlabel('Loop', fontsize=14, fontweight='bold')
plt.ylabel('Capacity ', fontsize=14, fontweight='bold')

plt.grid(True, linestyle='--', alpha=0.3)
plt.tight_layout()

plt.savefig('6F-HBC_capacity_all.png', dpi=300)
print("✅ 圖片已修正並輸出：6F-HBC_capacity_all.png")
plt.show()