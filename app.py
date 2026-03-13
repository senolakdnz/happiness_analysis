import streamlit as st
import pandas as pd
import joblib
import numpy as np

# 1. Modeli ve Ölçekleyiciyi Yükle
try:
    model = joblib.load('mutluluk_modeli.pkl')
    scaler = joblib.load('olcekleyici.pkl')
except:
    st.error("Model dosyaları (pkl) bulunamadı! Lütfen dosyaların app.py ile aynı klasörde olduğundan emin olun.")

st.set_page_config(page_title="Dijital Yaşam Analizi", page_icon="📊")

st.title("📊 Dijital Yaşam ve Mutluluk Anketi")
st.write("Lütfen durumunuza en uygun aralıkları seçiniz. Yanıtlarınıza göre mutluluk skorunuz hesaplanacaktır.")

# 2. Yardımcı Fonksiyon: Aralığı Sayıya Çevir
def aralik_to_sayi(secenek):
    # "2-4" gibi bir metni alır, ortalaması olan 3.0'ı döndürür
    if "-" in secenek:
        parcalar = secenek.split("-")
        return (float(parcalar[0]) + float(parcalar[1])) / 2
    return float(secenek)

# 3. Anket Formu
with st.form("gelismis_mutluluk_formu"):
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📱 Dijital Alışkanlıklar")
        q_cihaz = st.radio("Günlük toplam ekran süreniz kaç saat?", 
                           ["0-2", "2-4", "4-6", "6-8", "8-10", "10-14", "14+"], index=2)
        
        q_sosyal = st.radio("Sosyal medyada ne kadar vakit geçiriyorsunuz? (Dakika)", 
                            ["0-30", "30-60", "60-120", "120-240", "240-480", "480+"], index=2)
        
        q_kilit = st.radio("Günde telefon kilidini kaç kez açıyorsunuz?", 
                           ["0-30", "30-60", "60-100", "100-150", "150-250", "250+"], index=1)

        st.subheader("👤 Kişisel Bilgiler")
        q_yas = st.radio("Yaş aralığınız nedir?", 
                         ["13-18", "19-25", "26-35", "36-45", "46-60", "60+"], index=1)

    with col2:
        st.subheader("💤 Uyku ve Dinlenme")
        q_uyku_saat = st.radio("Günlük ortalama uyku süreniz?", 
                               ["0-4", "4-6", "6-8", "8-10", "10+"], index=2)
        
        q_uyku_kalite = st.radio("Uyku kalitenizi nasıl puanlarsınız? (1: Çok Kötü, 5: Mükemmel)", 
                                 ["1", "2", "3", "4", "5"], index=2)

        st.subheader("🧠 Ruh Hali ve Psikoloji")
        q_stres = st.radio("Genel stres seviyeniz? (1-10)", 
                           ["1-2", "3-4", "5-6", "7-8", "9-10"], index=2)
        
        q_anksiyete = st.radio("Anksiyete (kaygı) seviyeniz? (1-10)", 
                               ["1-2", "3-4", "5-6", "7-8", "9-10"], index=1)
        
        q_depresyon = st.radio("Depresif hissetme oranınız? (1-10)", 
                               ["1-2", "3-4", "5-6", "7-8", "9-10"], index=0)

    submit = st.form_submit_button("Analiz Et ve Sonucu Gör")

# 4. Tahmin ve Öneriler
if submit:
    # Seçenekleri sayısal verilere dönüştür (Orta noktaları kullanarak)
    v_yas = aralik_to_sayi(q_yas.replace("+", "-80"))
    v_cihaz = aralik_to_sayi(q_cihaz.replace("+", "-18"))
    v_sosyal = aralik_to_sayi(q_sosyal.replace("+", "-600"))
    v_kilit = aralik_to_sayi(q_kilit.replace("+", "-300"))
    v_uyku_saat = aralik_to_sayi(q_uyku_saat.replace("+", "-12"))
    v_uyku_kalite = float(q_uyku_kalite)
    v_stres = aralik_to_sayi(q_stres)
    v_anksiyete = aralik_to_sayi(q_anksiyete)
    v_depresyon = aralik_to_sayi(q_depresyon)

    # Modelin beklediği sütunları oluştur
    input_data = pd.DataFrame(0, index=[0], columns=scaler.feature_names_in_)
    input_data['age'] = v_yas
    input_data['device_hours_per_day'] = v_cihaz
    input_data['phone_unlocks'] = v_kilit
    input_data['social_media_mins'] = v_sosyal
    input_data['sleep_hours'] = v_uyku_saat
    input_data['sleep_quality'] = v_uyku_kalite
    input_data['stress_level'] = v_stres
    input_data['anxiety_score'] = v_anksiyete
    input_data['depression_score'] = v_depresyon
    
    # Türetilmiş özellikleri hesapla
    input_data['stress_load'] = v_stres + v_anksiyete + v_depresyon
    input_data['sleep_efficiency'] = v_uyku_saat * v_uyku_kalite
    input_data['usage_intensity'] = v_cihaz * v_kilit
    input_data['social_media_ratio'] = v_sosyal / (v_cihaz * 60 + 1)

    # Tahmin
    input_scaled = scaler.transform(input_data)
    skor = model.predict(input_scaled)[0]

    # --- SONUÇ EKRANI ---
    st.divider()
    st.subheader(f"Tahmini Mutluluk Puanınız: {skor:.2f} / 10")

    # İlerleme çubuğu ile görselleştirme
    st.progress(skor / 10)

    if skor >= 7.5:
        st.success("🌟 **Mükemmel Dengedesiniz!**")
        st.write("Mevcut alışkanlıklarınız zihinsel sağlığınızı koruyor. Fiziksel aktivitelerinizi çeşitlendirerek bu seviyeyi kalıcı kılabilirsiniz.")
    elif 5.5 <= skor < 7.5:
        st.warning("⚖️ **Gelişim Alanları Mevcut**")
        if v_stres > 5:
            st.write("- **Öneri:** Stres seviyeniz mutluluğunuzu kısıtlıyor. Günlük kısa meditasyonlar deneyebilirsiniz.")
        if v_cihaz > 6:
            st.write("- **Öneri:** Ekran süreniz yüksek. Akşamları 'dijital detoks' saatleri belirlemek size iyi gelecektir.")
    else:
        st.error("📉 **Dikkat Edilmesi Gereken Durum**")
        st.write("Mutluluk skorunuz düşük görünüyor. Özellikle uyku verimliliğinizi artırmak ve zihinsel yükünüzü (stres/anksiyete) azaltmak için profesyonel destek veya yaşam tarzı değişikliği düşünebilirsiniz.")