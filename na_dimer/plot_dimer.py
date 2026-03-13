#!/usr/bin/env python3
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import make_interp_spline

# =========================================================
# [控制台: 參數與單顆原子能量設定區]
# =========================================================
# 📝 請在這裡輸入你計算出來的「單顆 Na 原子能量 (eV)」
E_Na_DFT    = -0.21968699    # <-- 請替換為 DFT 的單顆 Na 能量
E_Na_DeepMD = -0.21968699    # <-- 請替換為 DeepMD 的單顆 Na 能量

# 📝 檔案名稱設定
FILE_DEEPMD = "Na_dimer_deepmd.txt"
FILE_DFT    = "Na_dimer_dft.txt"
CSVOUT      = "Na_dimer_binding_compare.csv"
PNGOUT      = "Na_dimer_binding_compare.png"

# 自訂 Y 軸範圍 (如要自動縮放請維持 None)
YMIN, YMAX, YSTEP = None, None, None  

# 全域字體設定 (高質感學術風格)
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial']
plt.rcParams['axes.linewidth'] = 1.5

# =========================================================
# [Station 1: 原料進場與清洗]
# =========================================================
def parse_txt(file_path):
    x, y = [], []
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                line = line.strip()
                # 略過空白行或是開頭為 # 的註解行
                if not line or line.startswith("#"):
                    continue
                parts = line.split()
                if len(parts) >= 2:
                    try:
                        x.append(float(parts[0]))
                        y.append(float(parts[1]))
                    except ValueError:
                        pass
    except FileNotFoundError:
        print(f"⚠️ 找不到檔案: {file_path}")
        return np.array([]), np.array([])
    
    # 按照距離 (X軸) 確保資料由小到大排序
    x = np.array(x)
    y = np.array(y)
    sorted_indices = np.argsort(x)
    return x[sorted_indices], y[sorted_indices]

# =========================================================
# [主程式區]
# =========================================================
def main():
    here = os.path.dirname(__file__)

    # --- Station 1: 雙線讀取資料 ---
    x_deep, y_total_deep = parse_txt(os.path.join(here, FILE_DEEPMD))
    x_dft,  y_total_dft  = parse_txt(os.path.join(here, FILE_DFT))

    # --- Station 2: 計算結合能 (Binding Energy) ---
    # 公式: E_bind = E_total - 2 * E_Na
    if x_deep.size > 0:
        y_bind_deep = y_total_deep - (2 * E_Na_DeepMD)
    else:
        y_bind_deep = np.array([])

    if x_dft.size > 0:
        y_bind_dft = y_total_dft - (2 * E_Na_DFT)
    else:
        y_bind_dft = np.array([])

    # --- Station 3: 裝箱出貨 (匯出合併的 CSV) ---
    csv_path = os.path.join(here, CSVOUT)
    df_deep = pd.DataFrame({'Dist_DeepMD(A)': x_deep, 'Binding_DeepMD(eV)': y_bind_deep})
    df_dft  = pd.DataFrame({'Dist_DFT(A)': x_dft, 'Binding_DFT(eV)': y_bind_dft})
    # 使用 concat 並排合併 (即使長度不同也能完美對齊)
    df_out = pd.concat([df_deep, df_dft], axis=1)
    df_out.to_csv(csv_path, index=False)

    # =========================================================
    # [Station 4: 視覺塗裝與出圖]
    # =========================================================
    plt.figure(figsize=(10, 7), dpi=300)

    # 繪製 DeepMD (平滑線，無標記)
    if x_deep.size > 3:
        x_smooth = np.linspace(x_deep.min(), x_deep.max(), 300)
        spline = make_interp_spline(x_deep, y_bind_deep, k=3)
        y_smooth = spline(x_smooth)
        plt.plot(x_smooth, y_smooth, "-", color="orange", linewidth=3, label="DeepMD", zorder=4)
    elif x_deep.size > 0:
        plt.plot(x_deep, y_bind_deep, "-", color="#00BFFF", linewidth=3, label="DeepMD", zorder=4)

    # 繪製 DFT (原始圓點，無線條)
    if x_dft.size > 0:
        plt.plot(x_dft, y_bind_dft, "o", color="#1f77b4", markersize=9, label="DFT", zorder=5)

    # 版面美化 (EOS 風格)
    plt.xlabel(r'Distance ($\AA$)', fontsize=18, fontweight='bold', labelpad=10)
    plt.ylabel('Binding Energy (eV)', fontsize=18, fontweight='bold', labelpad=10)
    #plt.title('Na Dimer Binding Energy', fontsize=22, fontweight='bold', pad=20)
    
    plt.xticks(fontsize=14)
    plt.yticks(fontsize=14)
    plt.grid(True, linestyle='--', alpha=0.5)
    
    # 畫一條 y=0 的虛線作為孤立原子狀態的參考基準
    plt.axhline(0, color='gray', linestyle='--', linewidth=1.5, zorder=1)
    plt.legend(fontsize=14, loc='best', frameon=True, shadow=True)

    # 設定 Y 軸
    ax = plt.gca()
    if (YMIN is not None) or (YMAX is not None):
        ax.set_ylim(YMIN, YMAX)
    if YSTEP is not None:
        import matplotlib.ticker as mticker
        ax.yaxis.set_major_locator(mticker.MultipleLocator(YSTEP))

    png_path = os.path.join(here, PNGOUT)
    plt.tight_layout()
    plt.savefig(png_path, bbox_inches='tight')
    
    print(f"✅ 計算完成！")
    print(f"   - 匯出數據: {CSVOUT}")
    print(f"   - 匯出圖片: {PNGOUT}")

if __name__ == "__main__":
    main()