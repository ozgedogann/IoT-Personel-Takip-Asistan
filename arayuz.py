import sqlite3
import os
import pandas as pd
import streamlit as st

st.title("🚢 Staj Projesi: IoT Personel Takip Asistanı")

# --- 1. BÖLÜM: VERİ SÜZME VE HAFIZAYA ALMA ---
secilen_tarih = st.date_input("Tarih Seçiniz:")

saat_listesi = [f"{i:02d}" for i in range(24)]
secilen_saat = st.selectbox("Saat Seçiniz:", saat_listesi)

if st.button("Verileri Getir"):
  yil = secilen_tarih.strftime("%Y")
  ay = secilen_tarih.strftime("%m")
  gun = secilen_tarih.strftime("%d")

  dosya_yolu = (
      f"data/enriched/{yil}/{ay}/{gun}/{secilen_saat}/rtls_enriched.parquet"
  )

  if os.path.exists(dosya_yolu):
    hareket_verisi = pd.read_parquet(dosya_yolu)

    # Veritabanından verileri çekiyoruz
    conn = sqlite3.connect("shipyard.db")
    personel_df = pd.read_sql_query(
        "SELECT PersonnelId, FullName, DepartmentId FROM Personnel", conn
    )
    lokasyon_df = pd.read_sql_query(
        "SELECT LocationId, LocationName FROM Location", conn
    )
    conn.close()

    # Verileri birleştiriyoruz
    birlesik_veri = pd.merge(
        hareket_verisi, personel_df, on="PersonnelId", how="left"
    )
    birlesik_veri = pd.merge(
        birlesik_veri, lokasyon_df, on="LocationId", how="left"
    )

    # Güvenli isim birleştirme (Sütunlar yoksa çökmez)
    ad = (
        birlesik_veri["PersonnelName"].astype(str)
        if "PersonnelName" in birlesik_veri.columns
        else ""
    )

    soyad = ""
    if "PersonelSurname" in birlesik_veri.columns:
      soyad = birlesik_veri["PersonelSurname"].astype(str)
    elif "PersonnelSurname" in birlesik_veri.columns:
      soyad = birlesik_veri["PersonnelSurname"].astype(str)

    if "FullName" not in birlesik_veri.columns or birlesik_veri[
        "FullName"
    ].isna().all():
      birlesik_veri["FullName"] = (ad + " " + soyad).str.strip()

    # Konum ismi kontrolü
    if "LocationName_x" in birlesik_veri.columns:
      birlesik_veri["Temiz_Konum"] = birlesik_veri["LocationName_x"].fillna(
          birlesik_veri.get("PhysicalZoneName", "Saha Alanı")
      )
    else:
      birlesik_veri["Temiz_Konum"] = birlesik_veri.get(
          "PhysicalZoneName", "Saha Alanı"
      )

    st.session_state["hafiza_veri"] = birlesik_veri
    st.success(
        f"Seçtiğiniz tarihteki ({yil}/{ay}/{gun} {secilen_saat}:00) veriler"
        " başarıyla yüklendi!"
    )
  else:
    st.error(
        f"Seçtiğiniz tarihte (`{dosya_yolu}`) klasöründe veri bulunamadı."
    )

# Hafızadaki veriyi gösterme
if "hafiza_veri" in st.session_state:
  tablo = st.session_state["hafiza_veri"]
  st.write("### Temizlenmiş Hareket Özeti")

  gosterilecek = [
      c
      for c in [
          "FullName",
          "DepartmentName",
          "Temiz_Konum",
          "CreatedTime",
          "IsForbiddenZone",
      ]
      if c in tablo.columns
  ]
  st.dataframe(tablo[gosterilecek])

# --- 2. BÖLÜM: GELİŞMİŞ NLP ASİSTAN SOHBETİ ---
st.divider()
st.subheader("💬 Akıllı Asistana Soru Sor")

def tr_lower(metin):
    return str(metin).replace('İ', 'i').replace('I', 'ı').replace('Ğ', 'ğ').replace('Ü', 'ü').replace('Ş', 'ş').replace('Ö', 'ö').replace('Ç', 'ç').lower()

soru = st.chat_input("Örn: En kalabalık yer neresi? / Bataryası düşük var mı? / Ahmet nerede?")

if soru:
    st.chat_message("user").write(soru)
    
    if 'hafiza_veri' in st.session_state:
        tablo = st.session_state['hafiza_veri']
        soru_kucuk = tr_lower(soru)
        cevap_verildi = False
        
        # 1. SORU TİPİ: Toplam Personel Sayısı
        if "kaç kişi" in soru_kucuk or "toplam" in soru_kucuk:
            toplam = tablo['FullName'].dropna().nunique()
            st.chat_message("assistant").write(f"📊 Seçilen saat diliminde sahada toplam **{toplam}** aktif personel tespit edildi.")
            cevap_verildi = True
            
        # 2. SORU TİPİ: En Kalabalık Bölge / Yoğunluk
        elif "kalabalık" in soru_kucuk or "yoğun" in soru_kucuk or "bölge" in soru_kucuk:
            if 'Temiz_Konum' in tablo.columns:
                en_yogun = tablo['Temiz_Konum'].value_counts().head(3)
                cevap = "📍 **En Yoğun Lokasyonlar:**\n\n"
                for konum, sayi in en_yogun.items():
                    cevap += f"- **{konum}:** {sayi} kişi\n"
                st.chat_message("assistant").write(cevap)
                cevap_verildi = True

        # 3. SORU TİPİ: Cihaz Batarya Durumu (IoT Metriği)
        elif "batarya" in soru_kucuk or "pil" in soru_kucuk:
            if 'BatteryValue' in tablo.columns:
                dusuk_pil = tablo[tablo['BatteryValue'] < 20]
                if not dusuk_pil.empty:
                    kisi_sayisi = dusuk_pil['FullName'].nunique()
                    st.chat_message("assistant").write(f"⚠️ **{kisi_sayisi}** personelin cihaz bataryası %20 seviyesinin altında!")
                else:
                    st.chat_message("assistant").write("🔋 Bütün cihazların batarya seviyesi güvenli bölgede (%20 üzerinde).")
                cevap_verildi = True

        # 4. SORU TİPİ: Operatör / Formen Sayısı
        elif "operatör" in soru_kucuk or "formen" in soru_kucuk:
            if 'IsOperator' in tablo.columns and "operatör" in soru_kucuk:
                op_sayisi = tablo[tablo['IsOperator'] == True]['FullName'].nunique()
                st.chat_message("assistant").write(f"👷 Sahada **{op_sayisi}** aktif operatör bulunuyor.")
                cevap_verildi = True
            elif 'IsFormen' in tablo.columns and "formen" in soru_kucuk:
                formen_sayisi = tablo[tablo['IsFormen'] == True]['FullName'].nunique()
                st.chat_message("assistant").write(f"🧢 Sahada **{formen_sayisi}** aktif formen bulunuyor.")
                cevap_verildi = True

        # 5. SORU TİPİ: Kişi Arama (Spesifik İsim)
        if not cevap_verildi and 'FullName' in tablo.columns:
            isimler = tablo['FullName'].dropna().unique()
            bulunan_kisi = None
            
            for isim in isimler:
                isim_kucuk = tr_lower(isim)
                parcalar = [p for p in isim_kucuk.split() if len(p) > 2]
                if isim_kucuk in soru_kucuk or any(p in soru_kucuk for p in parcalar):
                    bulunan_kisi = isim
                    break
            
            if bulunan_kisi:
                kisi_verisi = tablo[tablo['FullName'] == bulunan_kisi]
                konum = kisi_verisi.iloc[0].get('Temiz_Konum', 'Bilinmeyen Konum')
                zaman = kisi_verisi.iloc[0].get('CreatedTime', 'Bilinmeyen Zaman')
                
                cevap = f"**{bulunan_kisi}** adlı personeli inceledim.\n\n📍 **Konum:** {konum}\n🕒 **Zaman:** {zaman}"
                st.chat_message("assistant").write(cevap)
            else:
                st.chat_message("assistant").write(
                    "Sorduğun soruyu anlayamadım. Şunları sorabilirsin:\n"
                    "- *'En kalabalık yer neresi?'*\n"
                    "- *'Sahada kaç kişi var?'*\n"
                    "- *'Bataryası düşük olan var mı?'*\n"
                    "- *'Ahmet nerede?'*"
                )
    else:
        st.chat_message("assistant").write("Lütfen önce yukarıdan geçerli bir tarih ve saat seçip 'Verileri Getir' butonuna bas!")