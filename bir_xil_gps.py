import pandas as pd

def analyze_gps_patterns():
    # Toza jadvalni yuklash
    df = pd.read_csv('toza_jadval.csv')

    # GPS ustunidagi ortiqcha bo'shliqlarni tozalash (aniqlik uchun)
    df['gps'] = df['gps'].astype(str).str.strip()

    # ==========================================
    # a) Har bir agent uchun tashriflar soni va noyob GPS nuqtalari
    # ==========================================
    agent_gps_stats = df.groupby('agent').agg(
        tashriflar_soni=('id', 'size'),
        noyob_gps_soni=('gps', 'nunique'),
        noyob_dokonlar_soni=('store_name', 'nunique')
    ).reset_index()

    # ==========================================
    # b) Nisbatni chiqarish: noyob GPS ÷ tashriflar
    # ==========================================
    agent_gps_stats['gps_nisbat'] = (
        agent_gps_stats['noyob_gps_soni'] / agent_gps_stats['tashriflar_soni']
    ).round(3)

    # ==========================================
    # c) Eng past nisbatli 5 ta agentni ro'yxat qilish
    # ==========================================
    eng_past_5 = agent_gps_stats.sort_values(by='gps_nisbat', ascending=True).head(5)

    # Natijalarni ekranga chiqarish
    print("=========================================================")
    print("       ENG PAST GPS NISBATIGA EGA 5 TA AGENT")
    print("=========================================================")
    print(eng_past_5.to_string(index=False))
    print("=========================================================")
    print("\nXulosa: Bu agentlarda tushuntirib bo'lmaydigan naqsh bor va uni tekshirish kerak.")

    # Natijani alohida CSV faylga saqlab qo'yish (hisobot uchun)
    eng_past_5.to_csv('past_gps_agentlar.csv', index=False, encoding='utf-8-sig')

if __name__ == '__main__':
    analyze_gps_patterns()