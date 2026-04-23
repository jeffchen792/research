import pandas as pd
import matplotlib.pyplot as plt
from settings import apply_academic_style, NEB_MATERIALS, NEB_DISTANCES
from utils import parse_energies

# 套用全域學術排版
apply_academic_style()

# 啟動雙線迴圈 (一次跑完 6F 和 6Cl)
for mat_name, config in NEB_MATERIALS.items():
    print(f"🔄 開始處理產線: {mat_name} ...")
    
    # --- [Station 1: 進料] ---
    pbe_raw = parse_energies(config['file_pbe'], mock_base=config['mock_base_pbe'])
    r2scan_raw = parse_energies(config['file_r2scan'], mock_base=config['mock_base_r2scan'], mock_multiplier=1.2, mock_exp=1.5)
    deepmd_raw = parse_energies(config['file_deepmd'], mock_base=config['mock_base_deepmd'], mock_multiplier=1.1, mock_exp=1.3)

    # --- [Station 2: 加工 (歸零)] ---
    pbe_delta = pbe_raw - pbe_raw[0]
    r2scan_delta = r2scan_raw - r2scan_raw[0]
    deepmd_delta = deepmd_raw - deepmd_raw[0]

    # --- [Station 3: 包裝 (CSV)] ---
    df = pd.DataFrame({
        'Elongation_Distance_A': NEB_DISTANCES,
        'PBE_D3BJ_DeltaE_eV': pbe_delta,
        'r2scan_rVV10_DeltaE_eV': r2scan_delta,
        'DeepMD_DeltaE_eV': deepmd_delta
    })
    df.to_csv(config['out_csv'], index=False)
    print(f"✅ CSV Exported: {config['out_csv']}")

    # --- [Station 4: 展示出圖] ---
    plt.figure(figsize=(9, 7))

    plt.plot(NEB_DISTANCES, pbe_delta, 'o-', color='#1f77b4', linewidth=3, markersize=9, label='PBE ', zorder=5)
    #plt.plot(NEB_DISTANCES, r2scan_delta, 's--', color='#d62728', linewidth=3, markersize=9, label='r2scan ', zorder=4)
    plt.plot(NEB_DISTANCES, deepmd_delta, '^-.', color='#8e44ad', linewidth=3, markersize=10, label='DeePMD ', zorder=6)

    plt.title(f"Reaction Path of {config['title_prefix']} Bond Breaking", fontweight='bold', pad=20)
    plt.xlabel(r'Elongation Distance ($\AA$)', fontweight='bold')
    plt.ylabel(r'Relative Energy ($\Delta E$) [eV]', fontweight='bold')

    plt.grid(True, linestyle='--', alpha=0.5)
    plt.legend(loc='best') 
    
    # 根據不同材料動態調整 Y 軸上限 (如果需要的話)
    if "6F" in mat_name:
        plt.ylim(-0.2, 3.5)
    else:
        plt.ylim(-0.2, 2.2)

    plt.tight_layout()
    plt.savefig(config['out_png_neb'], dpi=300)
    plt.close() # 重要：關閉當前畫布，避免下一圈疊圖
    print(f"✅ 圖片出貨完成: {config['out_png_neb']}\n" + "-"*30)