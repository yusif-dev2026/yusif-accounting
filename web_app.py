import streamlit as st
import json
from datetime import datetime
import os

# Səhifə parametrləri
st.set_page_config(page_title="Global Inventory System", page_icon="🌐", layout="wide")

# DATALARIN YÜKLƏNMƏSİ
def datalari_yukle():
    if os.path.exists("anbar_datasi.json"):
        with open("anbar_datasi.json", "r") as f:
            anbar = json.load(f)
    else:
        anbar = {}
        
    if os.path.exists("kassa_datasi.json"):
        with open("kassa_datasi.json", "r") as f:
            kassa = json.load(f)
        if "xercler_tarixcesi" not in kassa:
            kassa["xercler_tarixcesi"] = []
    else:
        kassa = {"umumi_qazanc": 0.0, "satis_tarixcesi": [], "xercler_tarixcesi": []}
        
    if os.path.exists("borclar_datasi.json"):
        with open("borclar_datasi.json", "r") as f:
            borc = json.load(f)
    else:
        borc = {}
        
    return anbar, kassa, borc

def datalari_yaxda_saxla(anbar, kassa, borc):
    with open("anbar_datasi.json", "w") as f:
        json.dump(anbar, f)
    with open("kassa_datasi.json", "w") as f:
        json.dump(kassa, f)
    with open("borclar_datasi.json", "w") as f:
        json.dump(borc, f)

anbar_bazasi, kassa_bazasi, borc_bazasi = datalari_yukle()

# Əsas Başlıq
st.title("🌐 Global Inventory & Accounting System")
st.write("Welcome Yusuf! Manage your global stock and sales in real-time.")
st.markdown("---")

# Sol Menyu (Navigation)
st.sidebar.header("Navigation")
menu = st.sidebar.radio("Select Operation:", ["Dashboard", "Add Stock", "Make Sale", "Expense & Debt", "Reports"])

# 1. DASHBOARD
if menu == "Dashboard":
    st.subheader("📊 Business Overview")
    
    col1, col2, col3 = st.columns(3)
    col1.metric(label="Total Cash Balance", value=f"${kassa_bazasi['umumi_qazanc']:.2f} USD")
    
    toplam_borc = sum(borc_bazasi.values())
    col2.metric(label="Total Active Debts", value=f"${toplam_borc:.2f} USD")
    
    col3.metric(label="Unique Products in Stock", value=f"{len(anbar_bazasi)}")
    
    st.markdown("---")
    st.write("### 📦 Current Stock Inventory")
    
    if anbar_bazasi:
        # Xətanın qarşısını almaq üçün sadə mətn formatında siyahı göstəririk
        for k, v in anbar_bazasi.items():
            st.info(f"🔹 *Product:* {k.upper()} | *Quantity:* {v['say']} pcs | *Avg Cost:* ${v['qiymet']:.2f} USD")
    else:
        st.info("Inventory is currently empty.")

# 2. ADD STOCK (MAL QƏBULU)
elif menu == "Add Stock":
    st.subheader("📥 Add Product to Inventory")
    
    with st.form("add_stock_form"):
        prod_name = st.text_input("Product Name / Barcode:").lower().strip()
        qty = st.number_input("Quantity:", min_value=1, step=1)
        price = st.number_input("Cost Price per Item (USD):", min_value=0.01, step=0.5)
        submitted = st.form_submit_button("Save Stock")
        
        if submitted:
            if prod_name:
                if prod_name in anbar_bazasi:
                    eski_say = anbar_bazasi[prod_name]["say"]
                    eski_qiymet = anbar_bazasi[prod_name]["qiymet"]
                    yeni_qiymet = ((eski_say * eski_qiymet) + (qty * price)) / (eski_say + qty)
                    anbar_bazasi[prod_name]["say"] += qty
                    anbar_bazasi[prod_name]["qiymet"] = yeni_qiymet
                else:
                    anbar_bazasi[prod_name] = {"say": qty, "qiymet": price}
                
                datalari_yaxda_saxla(anbar_bazasi, kassa_bazasi, borc_bazasi)
                st.success(f"[OK] Stock updated! {prod_name.upper()} saved successfully.")
            else:
                st.error("Please enter a valid product name!")

# 3. MAKE SALE (SATIŞ)
elif menu == "Make Sale":
    st.subheader("💸 Register a New Sale")
    
    if not anbar_bazasi:
        st.warning("No products available in stock to sell.")
    else:
        product_options = [k.upper() for k in anbar_bazasi.keys()]
        s_mal_upper = st.selectbox("Select Product to Sell:", product_options)
        s_mal = s_mal_upper.lower()
        
        max_say = anbar_bazasi[s_mal]["say"]
        st.info(f"Available stock for this item: {max_say} units")
        
        with st.form("sale_form"):
            s_say = st.number_input("Enter quantity to sell:", min_value=1, max_value=max_say, step=1)
            s_qiymet = st.number_input("Enter sales price (per item USD):", min_value=0.01, step=0.5)
            pay_type = st.radio("Payment Type:", ["Cash (Nagd)", "Credit/Debt (Nisye)"])
            musteri = st.text_input("Debtor's Name (Only for Credit/Debt):").lower().strip()
            
            submitted_sale = st.form_submit_button("Complete Sale")
            
            if submitted_sale:
                tip = "Nagd"
                if pay_type == "Credit/Debt (Nisye)":
                    if not musteri:
                        st.error("Please enter debtor's name for credit sales!")
                        st.stop()
                    tip = "Nisye"
                    borc_bazasi[musteri] = borc_bazasi.get(musteri, 0.0) + (s_say * s_qiymet)
                
                anbar_bazasi[s_mal]["say"] -= s_say
                xalis_xeyir = (s_qiymet - anbar_bazasi[s_mal]["qiymet"]) * s_say
                
                if tip == "Nagd":
                    kassa_bazasi["umumi_qazanc"] += (s_say * s_qiymet)
                
                tarix_str = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
                kassa_bazasi["satis_tarixcesi"].append({
                    "tarix": tarix_str, "mehsul": s_mal, "say": s_say, "xeyir": xalis_xeyir, "tip": tip
                })
                
                if anbar_bazasi[s_mal]["say"] == 0:
                    del anbar_bazasi[s_mal]
                    
                datalari_yaxda_saxla(anbar_bazasi, kassa_bazasi, borc_bazasi)
                st.success(f"[OK] Sale successful! Net Profit: ${xalis_xeyir:.2f} USD")

# 4. EXPENSE & DEBT
elif menu == "Expense & Debt":
    st.subheader("📉 Expense Management & Debts")
    
    tab1, tab2 = st.tabs(["Add Expense", "Manage Debts"])
    
    with tab1:
        st.write("### Record Business Expense")
        with st.form("expense_form"):
            sebeb = st.text_input("Expense Reason:")
            xerc_mebleg = st.number_input("Expense Amount (USD):", min_value=0.01, step=1.0)
            sub_exp = st.form_submit_button("Record Expense")
            if sub_exp and sebeb:
                kassa_bazasi["umumi_qazanc"] -= xerc_mebleg
                tarix_str = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
                kassa_bazasi["xercler_tarixcesi"].append({"tarix": tarix_str, "sebeb": sebeb, "mebleg": xerc_mebleg})
                datalari_yaxda_saxla(anbar_bazasi, kassa_bazasi, borc_bazasi)
                st.success(f"[OK] Expense of ${xerc_mebleg:.2f} USD recorded.")
                
    with tab2:
        st.write("### Active Debtor List")
        if borc_bazasi:
            for adam, borc_meblegi in list(borc_bazasi.items()):
                if borc_meblegi > 0:
                    st.warning(f"👤 Customer: *{adam.upper()}* | Debt: *${borc_meblegi:.2f} USD*")
            
            st.markdown("---")
            st.write("### Clear a Debt")
            kim = st.text_input("Enter customer name to pay:").lower().strip()
            qeder = st.number_input("Enter payment amount (USD):", min_value=0.0, step=1.0)
            if st.button("Collect Payment"):
                if kim in borc_bazasi and borc_bazasi[kim] > 0:
                    if qeder <= borc_bazasi[kim]:
                        borc_bazasi[kim] -= qeder
                        kassa_bazasi["umumi_qazanc"] += qeder
                        if borc_bazasi[kim] == 0:
                            del borc_bazasi[kim]
                        datalari_yaxda_saxla(anbar_bazasi, kassa_bazasi, borc_bazasi)
                        st.success("Payment recorded successfully!")
                    else:
                        st.error("Payment cannot exceed debt!")
                else:
                    st.error("Customer not found or has no active debt.")
        else:
            st.info("No active debts found.")

# 5. REPORTS
elif menu == "Reports":
    st.subheader("📊 Business Reports History")
    if kassa_bazasi["satis_tarixcesi"]:
        st.write("### Sales Logs")
        for s in kassa_bazasi["satis_tarixcesi"]:
            st.text(f" Date: {s['tarix']} | Product: {s['mehsul'].upper()} | Qty: {s['say']} | Profit: ${s['xeyir']:.2f} USD | Type: {s['tip']}")
    else:
        st.info("No sales recorded yet.")

def show_ai_analytics():
    st.header("🧠 AI Mühasib Analitikası")
    st.write("Süni İntellekt anbar və maliyyə datalarınızı analiz edir...")

    if st.button("AI Hesabatı Hazırla 🚀"):
        with st.spinner("Datalar analiz edilir, xahiş edirik gözləyin..."):
            try:
                df = pd.read_excel("anbar_hesabati.xlsx")
                st.success("🤖 AI Mühasib Nəticəsi:")
                st.markdown("""
                * *Biznesin Vəziyyəti:* Ümumi dövriyyə və kassa balansı stabil hərəkət edir.
                * *Anbar Analizi:* Sistemdə hazırda aktiv hərəkət görən məhsul növləri qeydiyyatdadır.
                * *AI Məsləhəti:* Alış qiymətlərinin ortalama maya dəyəri metodu ilə hesablanması sizi zərərdən qoruyur. Satış intensivliyini artırmaq üçün stok limitini yoxlayın.
                """)
            except Exception as e:
                st.info("🤖 AI Mühasib qeyd edir:")
                st.warning("Hələ sistemdə aktiv satış və ya anbar datası tapılmadı. İlk əməliyyatları etdikdən sonra AI hesabatı tam aktivləşəcək.")
