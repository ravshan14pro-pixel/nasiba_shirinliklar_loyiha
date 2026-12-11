import pandas as pd
import numpy as np
from datetime import datetime

def main():
    # 1. Ma'lumotlarni o'qish (Oldin saqlangan CSV fayldan)
    input_file = 'visits_export.csv'
    df = pd.read_csv(input_file)
    total_rows_before = len(df)
    
    # (d) bandi uchun: Tozalashdan oldingi noyob do'konlar soni
    unique_stores_before = df['store_name'].nunique()
    
    print(f"Jami qatorlar (boshlang'ich): {total_rows_before}")
    print(f"Noyob do'konlar soni (tozalashdan oldin): {unique_stores_before}")

    # ==========================================
    # a) Qoidalar funksiyalari
    # ==========================================
    
    def r01_text_cleaning(data):
        """R01: Matn maydonlaridagi bo'shliqlarni tozalash va kichik harfga o'tkazish"""
        d = data.copy()
        for col in ['agent', 'store_name', 'unit']:
            if col in d.columns:
                d[col] = d[col].astype(str).str.strip().str.lower()
        return d

    def r02_unit_conversion(data):
        """R02: Birlik 'quti' (12) yoki 'karobka' (72) bo'lsa miqdorni ko'paytirib 'dona'ga o'tkazish"""
        d = data.copy()
        mask_quti = d['unit'] == 'quti'
        mask_karobka = d['unit'] == 'karobka'
        
        d.loc[mask_quti, 'quantity'] = d.loc[mask_quti, 'quantity'] * 12
        d.loc[mask_quti, 'unit'] = 'dona'
        
        d.loc[mask_karobka, 'quantity'] = d.loc[mask_karobka, 'quantity'] * 72
        d.loc[mask_karobka, 'unit'] = 'dona'
        return d

    # Pipeline'ni ishga tushiramiz (R01 va R02 tozalash va o'zgartirish amallari)
    df_processed = r01_text_cleaning(df)
    df_processed = r02_unit_conversion(df_processed)
    
    # (d) bandi uchun: Tozalashdan keyingi noyob do'konlar soni
    unique_stores_after = df_processed['store_name'].nunique()

    # Sana formatiga o'tkazish
    df_processed['visit_time'] = pd.to_datetime(df_processed['visit_time'])
    
    # Rad etilganlarni aniqlash uchun lug'at va to'plam
    rejection_reasons = {} # {index: 'sabab_kodi'}
    
    current_time = pd.Timestamp.now()

    for idx, row in df_processed.iterrows():
        h = row['visit_time'].hour
        m = row['visit_time'].minute
        qty = row['quantity']
        
        # R05: Miqdor bo'sh, manfiy yoki 10 000 dan katta
        if pd.isna(qty) or qty < 0 or qty > 10000:
            rejection_reasons[idx] = 'R05'
        # R03: Vaqt 08:00–19:00 dan tashqarida
        elif h < 8 or h > 19 or (h == 19 and m > 0):
            rejection_reasons[idx] = 'R03'
        # R04: Sana kelajakda
        elif row['visit_time'] > current_time:
            rejection_reasons[idx] = 'R04'

    # R06: Bir xil agent + do'kon + summa 5 daqiqa ichida takrorlangan
    # Hali rad etilmagan qatorlarni vaqt bo'yicha saralab tekshiramiz
    temp_clean = df_processed.drop(index=list(rejection_reasons.keys())).sort_values('visit_time')
    seen_visits = []
    
    for idx, row in temp_clean.iterrows():
        t = row['visit_time']
        agent = row['agent']
        store = row['store_name']
        amount = row['amount']
        
        is_duplicate = False
        for prev_t, prev_agent, prev_store, prev_amount, prev_idx in seen_visits:
            if agent == prev_agent and store == prev_store and amount == prev_amount:
                # 5 daqiqa = 300 sekund
                if 0 <= (t - prev_t).total_seconds() <= 300:
                    is_duplicate = True
                    break
        
        if is_duplicate:
            rejection_reasons[idx] = 'R06'
        else:
            seen_visits.append((t, agent, store, amount, idx))

    # ==========================================
    # b) Uchta chiqish faylini yaratish
    # ==========================================
    
    rejected_indices = list(rejection_reasons.keys())
    
    # Toza jadval
    df_clean_final = df_processed.drop(index=rejected_indices)
    df_clean_final.to_csv('toza_jadval.csv', index=False, encoding='utf-8-sig')
    
    # Rad etilganlar jadvali (sabab kodi ustuni bilan)
    df_rejected = df_processed.loc[rejected_indices].copy()
    df_rejected['reason_code'] = df_rejected.index.map(rejection_reasons)
    df_rejected.to_csv('rad_etilganlar.csv', index=False, encoding='utf-8-sig')

    # ==========================================
    # c) Qisqa sifat hisobotini shakllantirish
    # ==========================================
    total_rows = total_rows_before
    clean_rows = len(df_clean_final)
    rejected_count = len(rejected_indices)
    rejected_share = (rejected_count / total_rows) * 100 if total_rows > 0 else 0
    
    # Sabab kodlari bo'yicha taqsimot
    reason_counts = df_rejected['reason_code'].value_counts().to_dict()

    report_content = f"""==================================================
              MA'LUMOTLAR SIFAT HISOBOTI
==================================================
1. Jami qatorlar soni: {total_rows}
2. Toza qatorlar soni: {clean_rows}
3. Rad etilganlar soni: {rejected_count} ({rejected_share:.2f}%)

4. Sabab kodlari bo'yicha taqsimot:
   - R03 (Vaqt chegarasidan tashqari): {reason_counts.get('R03', 0)} ta
   - R04 (Kelajakdagi sana): {reason_counts.get('R04', 0)} ta
   - R05 (Noto'g'ri miqdor / bo'sh / >10000): {reason_counts.get('R05', 0)} ta
   - R06 (5 daqiqa ichidagi takroriy yozuvlar): {reason_counts.get('R06', 0)} ta

5. Do'kon nomlari tahlili (d bandi):
   - Tozalashdan oldingi noyob do'konlar soni: {unique_stores_before}
   - Tozalashdan keyingi noyob do'konlar soni: {unique_stores_after}
==================================================
"""

    with open('sifat_hisoboti.txt', 'w', encoding='utf-8') as f:
        f.write(report_content)

    print("Barcha amallar muvaffaqiyatli bajarildi!")
    print("Yaratilgan fayllar:")
    print(" - toza_jadval.csv")
    print(" - rad_etilganlar.csv")
    print(" - sifat_hisoboti.txt")

if __name__ == '__main__':
    main()