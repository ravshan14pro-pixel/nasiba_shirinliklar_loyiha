import pandas as pd

def calculate_bonus_impact():
    # 1. Ma'lumotlarni yuklash
    df_raw = pd.read_csv('visits_export.csv')
    df_clean = pd.read_csv('toza_jadval.csv')

    # ==========================================
    # a) Tozalashdan oldingi va keyingi tashriflar soni
    # ==========================================
    total_sample_visits = len(df_raw)
    clean_sample_visits = len(df_clean)
    rejected_sample_visits = total_sample_visits - clean_sample_visits

    # Namunadagi nosozlik ulushi (foizda va nisbatda)
    defect_rate = rejected_sample_visits / total_sample_visits

    # ==========================================
    # b) Butun tizimga (61 600 tashrif) qo'llash
    # ==========================================
    system_total_visits = 61600
    estimated_defect_visits = system_total_visits * defect_rate

    # ==========================================
    # c) Tashrif bonusi bo'yicha ortiqcha to'lov
    # ==========================================
    visit_bonus_rate = 15000  # so'm
    overpaid_visit_bonus = estimated_defect_visits * visit_bonus_rate

    # ==========================================
    # d) Birlik xatolari sababli 3% savdo bonusi xatosi
    # ==========================================
    # Toza tashriflar ulushiga to'g'ri keladigan tizimdagi oylik aylanma (savdo summasi)ni baholash:
    # Avval namunadagi toza tashriflarning o'rtacha buyurtma qiymatini topamiz
    avg_clean_order_amount = df_clean['amount'].mean()
    
    # Butun tizimdagi toza tashriflar soni:
    estimated_clean_visits = system_total_visits - estimated_defect_visits
    
    # Butun tizimning joriy (2.3% ga oshib ketgan) oylik savdo hajmi:
    current_system_revenue = estimated_clean_visits * avg_clean_order_amount
    
    # Xato 2.3% ga oshirib yuborgan bo'lsa, asl (haqiqiy) savdo hajmi:
    # current_revenue = true_revenue * (1 + 0.023)
    true_system_revenue = current_system_revenue / 1.023
    
    # Ortiqcha ko'rsatilgan buyurtma qiymati:
    overstated_revenue = current_system_revenue - true_system_revenue
    
    # Undan kelib chiqadigan 3% bonus xatosi:
    sales_bonus_rate = 0.03
    overpaid_sales_bonus = overstated_revenue * sales_bonus_rate

    # ==========================================
    # e) Oylik va yillik jami ortiqcha to'lov
    # ==========================================
    # Barcha hisob-kitoblar 1 oylik (61 600 tashrif) ma'lumot asosida olingan bo'lsa:
    monthly_total_overpayment = overpaid_visit_bonus + overpaid_sales_bonus
    yearly_total_overpayment = monthly_total_overpayment * 12

    # ==========================================
    # Natijalarni chop etish va faylga saqlash
    # ==========================================
    report = f"""==================================================
         BONUSGA TA'SIR VA MOLIYAVIY HISOBOT
==================================================
a) Namunadagi tashriflar taqqoslanishi:
   - Tozalashdan oldingi tashriflar: {total_sample_visits:,} ta
   - Tozalashdan keyingi tashriflar: {clean_sample_visits:,} ta
   - Nosoz (rad etilgan) tashriflar: {rejected_sample_visits:,} ta ({defect_rate*100:.2f}%)

b) Butun tizim (61 600 tashrif) bo'yicha baholash:
   - Taxminiy nosoz tashriflar soni: {estimated_defect_visits:,.0f} ta

c) Tashrif bonusi bo'yicha ortiqcha to'lov (15 000 so'm/tashrif):
   - Ortiqcha tashrif bonusi: {overpaid_visit_bonus:,.0f} so'm

d) Birlik xatolari (2.3% oshish) va 3% savdo bonusi xatosi:
   - O'rtacha toza buyurtma qiymati: {avg_clean_order_amount:,.0f} so'm
   - Tizimdagi joriy savdo hajmi: {current_system_revenue:,.0f} so'm
   - Ortiqcha ko'rsatilgan savdo qiymati: {overstated_revenue:,.0f} so'm
   - 3% bonus bo'yicha ortiqcha to'lov: {overpaid_sales_bonus:,.0f} so'm

e) Jami ortiqcha to'lov (Tashrif bonusi + Savdo bonusi):
   - Oylik jami ortiqcha to'lov: {monthly_total_overpayment:,.0f} so'm
   - Yillik jami ortiqcha to'lov: {yearly_total_overpayment:,.0f} so'm
==================================================
"""
    print(report)
    with open('bonus_hisoboti.txt', 'w', encoding='utf-8') as f:
        f.write(report)

if __name__ == '__main__':
    calculate_bonus_impact()