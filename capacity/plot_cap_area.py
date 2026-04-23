# plot_bind_cap.py
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import settings

# ==========================================
# 唯一需要改的地方：鹵素種類
# ==========================================
HALO = "Cl"  # 改這裡切換材料: "F" 或 "Cl"
# ==========================================
TARGET = f"6{HALO}-HBC"
SMOOTH_WINDOW = 40

settings.apply_academic_style()
params       = settings.MATERIALS[TARGET]
filename     = params["filename"]  # 請確保指向 F_all_gcmc_data.txt
color_strain = params["color_strain"]

# --- 讀取數據並提取 Volume 與 LZ ---
print(f"正在讀取 {filename} ...")
# 自動過濾掉非數據行的 Header
df_raw = pd.read_csv(filename, sep=r'\s+', header=None, names=range(9), on_bad_lines='skip')

df = pd.DataFrame({
    'Loop':     pd.to_numeric(df_raw[0], errors='coerce'),
    'Na':       pd.to_numeric(df_raw[2], errors='coerce'),
    'Capacity': pd.to_numeric(df_raw[3], errors='coerce'),
    'Volume':   pd.to_numeric(df_raw[4], errors='coerce'), # 讀取體積 (Volume)
    'Height':   pd.to_numeric(df_raw[5], errors='coerce'), # 讀取Z軸高 (LZ)
    'Mu':       pd.to_numeric(df_raw[8], errors='coerce'),
}).dropna().reset_index(drop=True)

print(f"共成功讀取 {len(df)} 筆有效熱力學紀錄")

# 計算真正的 XY 面積 (Area = Volume / Lz)
df['Area'] = df['Volume'] / df['Height']

# 動態獲取初始 XY 面積 (A0) 作為膨脹率基準 (若 settings 沒給，取第一步)
A0 = params.get("A0", df['Area'].iloc[0])
print(f"基準 XY 面積 (A0) 設定為: {A0:.4f} Å²")

# 計算 XY 面積膨脹率 (%)
df['Area_Strain'] = (df['Area'] - A0) / A0 * 100

# --- 平衡後數據篩選與平滑 ---
dense_data = []
for mu in sorted(df['Mu'].unique()):
    sub = df[df['Mu'] == mu].sort_values('Loop')
    if len(sub) < 10:
        continue
    # 取後半段熱平衡數據
    dense_data.append(sub.iloc[int(len(sub) * 0.5):].copy())

plot_df = pd.concat(dense_data).sort_values('Capacity')
plot_df['Area_Strain_Smooth'] = plot_df['Area_Strain'].rolling(window=SMOOTH_WINDOW, center=True).mean()

# --- 輸出 csv ---
csv_file = f'{TARGET}_area_expansion.csv'
plot_df[['Capacity', 'Area_Strain', 'Area_Strain_Smooth']].to_csv(csv_file, index=False)
print(f"✅ CSV 已輸出: {csv_file}")

# --- 繪圖 ---
fig, ax1 = plt.subplots(figsize=settings.PLOT_CONFIG["figsize"])
x = plot_df['Capacity']

ax1.plot(x, plot_df['Area_Strain'],        's', color=color_strain, markersize=1, alpha=0.05, label='_nolegend_')
ax1.plot(x, plot_df['Area_Strain_Smooth'], '-', color=color_strain, linewidth=2,  label='XY Area Expansion')

ax1.set_xlabel(r'Capacity (mAhg$^{-1}$)', fontweight='bold')
ax1.set_ylabel('XY Area Expansion (%)', color=color_strain, fontweight='bold')
ax1.tick_params(axis='y', labelcolor=color_strain, width=2)

for spine in ax1.spines.values():
    spine.set_linewidth(2)
ax1.spines['left'].set_color(color_strain)

ax1.legend(loc='upper left', frameon=True ,fontsize=16)

# --- 輸出圖片 ---
plt.tight_layout()
fmt         = settings.PLOT_CONFIG["format"]
output_file = f'{TARGET}_area_expansion.{fmt}'
plt.savefig(output_file, format=fmt,
            dpi=settings.PLOT_CONFIG["dpi"],
            bbox_inches=settings.PLOT_CONFIG["bbox_inches"])
print(f"✅ 圖表已輸出: {output_file}")
plt.show()