import pandas as pd
import numpy as np
from scipy.optimize import curve_fit
import matplotlib.pyplot as plt

# --- 階段一：原料進場 ---
df_f = pd.read_csv('6F_HBC_Breaking_English.csv')
df_cl = pd.read_csv('6Cl_HBC_Breaking_English.csv')

# --- 階段二：精準裁切 (擷取第2到9的點, 即 index 1 到 8) ---
x_f = df_f['Distance_A'].iloc[3:9].values
y_f = df_f['PBE_3Na_DeltaE'].iloc[3:9].values

x_cl = df_cl['Elongation_Distance_A'].iloc[3:9].values
y_cl = df_cl['PBE_3Na_DeltaE_eV'].iloc[3:9].values

# --- 階段三：數學加工 (定義彈簧位能公式並擬合) ---
def spring_potential(x, k):
    return 0.5 * k * x**2

# 擬合找出 k (單位: eV/A^2)
popt_f, _ = curve_fit(spring_potential, x_f, y_f)
k_f_ev = popt_f[0]

popt_cl, _ = curve_fit(spring_potential, x_cl, y_cl)
k_cl_ev = popt_cl[0]

# --- 階段四：單位換算 (轉換為 N/m) ---
ev_to_nm = 16.0217662
k_f_nm = k_f_ev * ev_to_nm
k_cl_nm = k_cl_ev * ev_to_nm

print(f"F spring constant: {k_f_ev:.4f} eV/A^2 ({k_f_nm:.2f} N/m)")
print(f"Cl spring constant: {k_cl_ev:.4f} eV/A^2 ({k_cl_nm:.2f} N/m)")