import sqlite3
from datetime import datetime
from datetime import timedelta
import yfinance as yf

class BorsaBotuKullaniciArayuz:
    def __init__(self, aktif_kullanici):
        self.aktif_kullanici=aktif_kullanici
        self.durum=True

    def borsa_botu_calistir(self):
        print("Borsa botu başlatılıyor...")
        self.connect_db()
        self.kullanici_database_var_mi()
        self.menu_borsa_islemleri()
        
    def kullanici_database_var_mi(self):
        self.cursor.execute("CREATE TABLE IF NOT EXISTS borsa_kullanicilar (kullanici_ad TEXT, hisse_ad TEXT, toplam_hisse_sayisi REAL,telegram_id TEXT)")
        self.cursor.execute("CREATE TABLE IF NOT EXISTS borsa_kullanici_islem_gecmisi (kullanici_ad TEXT, hisse_ad TEXT, hisse_sayisi REAL, islem_turu TEXT, islem_tarihi TEXT, islem_fiyati REAL)")
        self.cursor.execute("CREATE TABLE IF NOT EXISTS borsa_kullanicilar_durum_takibi (kullanici_ad TEXT, hisse_ad TEXT, toplam_hisse_sayisi REAL, anlik_degeri REAL, genel_bakiye REAL, sonuc_sozel TEXT, sonucsayisal REAL)")
        self.cursor.execute("CREATE TABLE IF NOT EXISTS istekteki_hisseler_listesi (kullanici_ad TEXT, istekteki_hisse_ad TEXT, hedef_fiyat REAL)")
        self.cursor.execute("CREATE TABLE IF NOT EXISTS uyari_gecmisi (hisse_ad TEXT, sinyal_turu TEXT, eski_sonuc TEXT, yeni_sonuc TEXT, skor INTEGER, tarih TEXT)")
        self.connect.commit()
    def menu_borsa_islemleri(self):
        while True:
            try:
                secim=int(input("Lütfen yapmak istediğiniz işlemi seçiniz.\n1) Borsadaki Sahip Olunan Hisselerin Şu Anki Durumu\n2) Almayı Düşündüğüm Hisseler\n3) Son Uyarılarım\n4)Son Haberler\n5) Genel Ayarlar\n6) Ana Menüye Geri Dön"))
                if secim==1:
                    self.borsadaki_sahip_olunan_hisselerin_su_anki_durumu()
                elif secim==2:
                    self.almayi_dusundugum_hisseler()
                elif secim==3:
                    self.son_uyarilarim()
                elif secim==4:
                    self.son_haberler()
                elif secim==5:
                    self.genel_ayarlar()
                elif secim==6:
                    self.cikis_yap()
                else:
                    print("Lütfen 1 ila 7 arasında bir tam sayı belirleyiniz.")
            except ValueError:
                print("Lütfen bir sayı giriniz.")
    
    def borsadaki_sahip_olunan_hisselerin_su_anki_durumu(self):
        while True:
            try:
                secim=int(input("Lütfen yapmak istediğiniz işlemi seçiniz.\n1) Portföyü GÖtüntüle\n2) Portföy hisse işlemleri\n3) Portföyden Hisse Sil\n4) İşlem Geçmişine Bakın \n5) Borsa İşlem Geçmişinden Veri Sil \n6) Borsa Sisteminin ana menüsüne dön:"))
                if secim==1:
                    self.portfoyu_goster()
                elif secim==2:
                    self.portfoy_hisse_islemleri()
                elif secim==3:
                    self.portfoyden_hisse_sil()
                elif secim==4:
                    self.islem_gecmisi()
                elif secim==5:
                    self.gecmis_islem_sil()
                elif secim==6:
                    return
                else:
                    print("Lütfen 1 ila 6 arasında bir tam sayı belirleyiniz.")
            except ValueError:
                print("Lütfen bir sayı giriniz.")
    
    def portfoyu_goster(self):
        while True:
            try:
                secim= int(input("Potrfoyü Genel görmek için 1'e,\n Özel hisse hisse görmek isterseniz 2'ye, Sistemde geriye gitmek için 3'e, Tamamen borsa botundan çıkmak için 4'e basınız."))
                if secim==1:
                    self.portfoyu_genel_goster()
                elif secim==2:
                    self.portfoyu_ozel_goster()
                elif secim==3:
                    return
                elif secim ==4:
                    self.cikis_yap()
                else:
                    print("Lütfen 1 veya 2'ye basınız!")
            except ValueError:
                print("Lütfen bir sayı giriniz!")

    def portfoyu_genel_goster(self):
        print("Hisseleriniz Yazdırılıyor...")
        self.cursor.execute("SELECT * FROM borsa_kullanicilar_durum_takibi WHERE kullanici_ad=?",(self.aktif_kullanici,))
        deger=self.cursor.fetchall()
        if not deger:
            print("Sistemde Kaydedilmiş bir hisseniz yoktur!")
        print(deger)
        self.en_sondaki_cikis_sansi()

    def portfoyu_ozel_goster(self):
        self.cursor.execute("SELECT (hisse_ad) FROM borsa_kullanicilar_durum_takibi WHERE kullanici_ad=?",(self.aktif_kullanici,))
        hisseler=self.cursor.fetchall()
        if not hisseler:
            print("Sistemde size ait hisse bulunmamaktadır!")
        print("Elnizde bulunan hisseler şunlardır:")
        print(hisseler)
        secilen=input("Lütfen görmek istediğiniz hissenin kodunu yazınız.").upper()
        self.cursor.execute("SELECT * FROM borsa_kullanicilar_durum_takibi WHERE kullanici_ad=? AND hisse_ad=?",(self.aktif_kullanici,secilen))
        hissedegerleri=self.cursor.fetchall()
        print(hissedegerleri) 
        self.en_sondaki_cikis_sansi()

    def portfoy_hisse_islemleri(self):
        while True:
            try:
                secim=int(input("Portföye hisse eklemek için 1'e, Portfoydeki hisse satışınız için 2'ye basınız:"))
                if secim==1:
                    self.portfoye_hisse_ekle()
                elif secim==2:
                    self.portfoydeki_hisseyi_sat()
                else:
                    print("Lütfen 1 veya 2 sayısını giriniz!")
            except ValueError:
                print("Lütfen bir sayı giriniz!")
            
    def portfoye_hisse_ekle(self):
        hissead=input("Lütfen satın aldığınız Hissenin kodunu yazınız.").upper()
        while True:
            try:
                hissealis=float(input("Lütfen satın aldığınız Hissenin 1 tane alış fiyatını yazınız."))
                hissesayisi=float(input("Lütfen satın aldığınız hissenin sayısını yazınız."))
                if hissesayisi and hissealis:
                    break
            except ValueError:
                print("Lütfen Hisse sayısı ve alış fiyatı için sayı giriniz!")
        islemturu="ALIS"
        islemani=datetime.now().isoformat()
        self.cursor.execute("INSERT INTO borsa_kullanici_islem_gecmisi (kullanici_ad,hisse_ad,hisse_sayisi,islem_turu,islem_tarihi,islem_fiyati) VALUES (?,?,?,?,?,?)",(self.aktif_kullanici,hissead,hissesayisi,islemturu,islemani,hissealis))
        self.connect.commit()
        print("İşleminiz Gerçekleşmiştir.")
        self.en_sondaki_cikis_sansi()

    def portfoydeki_hisseyi_sat(self):
        self.cursor.execute("SELECT rowid,hisse_ad FROM borsa_kullanicilar Where kullanici_ad=?",(self.aktif_kullanici,))
        hisseler=self.cursor.fetchall()
        if not hisseler:
            print("Elinizde bir hisse bulunmamaktadır.")
            return
        print("Şuanda elinizde bulunan hisseler altaki gibidir:")
        print(hisseler)
        hissead=input("Lütfen satığınız Hissenin kodunu yazınız.").upper()
        while True:
            try:
                hissealis=float(input("Lütfen satığınız Hissenin 1 tane alış fiyatını yazınız."))
                hissesayisi=float(input("Lütfen satığınız Hissenin sayısını yazınız."))
                if hissesayisi and hissealis:
                    break
            except ValueError:
                print("Lütfen Hisse sayısı ve satış fiyatı için sayı giriniz!")
        islemturu="SATIS"
        islemani=datetime.now().isoformat()
        self.cursor.execute("INSERT INTO borsa_kullanici_islem_gecmisi (kullanici_ad,hisse_ad,hisse_sayisi,islem_turu,islem_tarihi,islem_fiyati) VALUES (?,?,?,?,?,?)",(self.aktif_kullanici,hissead,hissesayisi,islemturu,islemani,hissealis))
        self.connect.commit()
        print("İşleminiz Gerçekleşmiştir.")
        self.en_sondaki_cikis_sansi()

    def portfoyden_hisse_sil(self):
        self.cursor.execute("SELECT rowid,hisse_ad FROM borsa_kullanicilar Where kullanici_ad=?",(self.aktif_kullanici,))
        hisseler=self.cursor.fetchall()
        if not hisseler:
            print("Elinizde bir hisse bulunmamaktadır.")
            return
        print("Şuanda elinizde bulunan hisseler altaki gibidir:")
        print(hisseler)
        while True:
            try:
                secim=int(input("Hangisini silmek istiyorsanız satır numarasını sayıyla yazınız:"))
                self.cursor.execute("SELECT hisse_ad FROM borsa_kullanicilar where kullanici_ad=? AND rowid=?",(self.aktif_kullanici,secim))
                deneme=self.cursor.fetchone()
                if not deneme:
                    print("Lütfen varolan bir satır numarası giriniz!")
                    continue
                hisse_ad=deneme[0]
                break
            except ValueError:
                print("Lütfen sadece bir sayı giriniz!")
        self.cursor.execute("DELETE FROM borsa_kullanici_islem_gecmisi WHERE kullanici_ad=? AND hisse_ad=?",(self.aktif_kullanici,hisse_ad))
        self.cursor.execute("DELETE FROM borsa_kullanicilar_durum_takibi WHERE kullanici_ad=? AND hisse_ad=?",(self.aktif_kullanici,hisse_ad))
        self.cursor.execute("DELETE FROM borsa_kullanicilar WHERE kullanici_ad=? AND hisse_ad=?",(self.aktif_kullanici,hisse_ad))
        self.connect.commit()
        
        print("İşleminiz Gerçekleşmiştir!")
        self.en_sondaki_cikis_sansi()
    
    def islem_gecmisi(self):
        while True:
            try:
                baslangic=int(input("Lütfen ne kadar eski bir günden, bu güne bakmak istediğinizi sayıyla yazınız."))
                break
            except ValueError:
                print("Lütfen sadece sayı giriniz!")
        hangi_gun=datetime.now()-timedelta(days=baslangic)
        hangi_gun=hangi_gun.isoformat()
        self.cursor.execute("SELECT * FROM borsa_kullanici_islem_gecmisi Where kullanici_ad=? AND islem_tarihi>=? ORDER BY islem_tarihi DESC",(self.aktif_kullanici,hangi_gun))
        sonuc=self.cursor.fetchall()
        print("{} Günlük işlem geçmişiniz şu şekildedir:".format(baslangic))
        print(sonuc)
        input("Devam etmek için birşeye tıklayın.")
        self.en_sondaki_cikis_sansi()  

    def gecmis_islem_sil(self):
        while True:
            try:
                baslangic=int(input("Lütfen ne kadar eski bir günden, bu güne bakmak istediğinizi sayıyla yazınız."))
                break
            except ValueError:
                print("Lütfen sadece sayı giriniz!")
        hangi_gun=datetime.now()-timedelta(days=baslangic)
        hangi_gun=hangi_gun.isoformat()
        self.cursor.execute("SELECT * FROM borsa_kullanici_islem_gecmisi Where kullanici_ad=? AND islem_tarihi>=? ORDER BY islem_tarihi DESC",(self.aktif_kullanici,hangi_gun))
        sonuc=self.cursor.fetchall()
        print("{} Günlük işlem geçmişiniz şu şekildedir:".format(baslangic,))
        print(sonuc)
        while True:
            try:
                istenen=int(input("Lütfen silmek istediğiniz işlemin satır numarasını giriniz"))
                while True:
                    try:
                        istenen = int(input("Lütfen silmek istediğiniz işlemin satır numarasını giriniz"))
                        self.cursor.execute("SELECT 1 FROM borsa_kullanici_islem_gecmisi WHERE kullanici_ad=? AND rowid=?",(self.aktif_kullanici, istenen))
                        kontrol = self.cursor.fetchone()
                        if not kontrol:
                            print("Lütfen gerçekten varolan bir satır numarası giriniz!")
                            continue
                        break
                    except ValueError:
                        print("Lütfen bir sayı giriniz!")
            except ValueError:
                print("Lütfen bir sayı giriniz!")
        self.cursor.execute("DELETE FROM borsa_kullanici_islem_gecmisi WHERE rowid=?",(istenen,))
        self.connect.commit()
        print("İşleminiz Gerçekleşmiştir!")
        self.en_sondaki_cikis_sansi()

    def almayi_dusundugum_hisseler(self):
        while True:
            try:
                secim= int(input("Almayı istediklerinizi görmek için 1'e\nAlmayı istediklerinize bir hisse eklemek için 2'ye\n Almayı istediklerinizden bir hisseyi silmek için 3'e\nİzleme takip kriterleri için ise 4'e basınız."))
                if secim==1:
                    self.almayi_istediklerimi_gor()
                    self.almayi_istediklerimin_analizleri()
                elif secim==2:
                    self.almayi_istediklerime_hisse_ekle()
                elif secim==3:
                    self.almayi_istediklerimden_hisse_sil()
                elif secim==4:
                    self.izleme_takip_kriterleri()
                else:
                    print("Lütfen 1, 2 veya 3'e basınız!")
            except ValueError:
                print("Lütfen bir sayı giriniz!")

    def almayi_istediklerime_hisse_ekle(self):
        isim=input("Lütfen takip etmeyi eklemek istediğiniz hisse adı giriniz:").upper()
        while True:
            try:
                hedef_fiyat=float(input("Lütfen hedef fiyat düşüncenizi yazınız."))
                if hedef_fiyat:
                    break
            except ValueError:
                print("Lütfen bir sayı olarak giriniz:")
        self.cursor.execute("INSERT INTO istekteki_hisseler_listesi (kullanici_ad,istekteki_hisse_ad,hedef_fiyat) VALUES(?,?,?)",(self.aktif_kullanici,isim,hedef_fiyat))
        self.connect.commit()
        print("İşleminiz gerçekleşmiştir.")
        self.en_sondaki_cikis_sansi()
    def almayi_istediklerimi_gor(self):
        self.cursor.execute("SELECT * FROM istekteki_hisseler_listesi WHERE kullanici_ad=?",(self.aktif_kullanici))
        sonuc=self.cursor.fetchall()
        print("Almayı istediğiniz hisseler listesi aşağıdaki gibidir.")
        print(sonuc)
    def almayi_istediklerimin_analizleri(self):
        self.cursor.execute("SELECT istekteki_hisse_ad FROM istekteki_hisseler_listesi WHERE kullanici_ad=?",(self.aktif_kullanici,))
        sonuc=self.cursor.fetchall()
        for i in sonuc:
            hisse_kodu=i[0]
            self.cursor.execute("SELECT for_indi_Durumu,yirmigunlukMA,elligunlukMA,ikiyuzgunlukMA,genelMA,rsi,genelskor,tarih FROM indikator_formasyon_takip WHERE hisse_ad=? ORDER BY tarih DESC LIMIT 1",(hisse_kodu,))
            analiz=self.cursor.fetchall()
            print("{} Hissesine Ait Analizler:".format(hisse_kodu))
            print(analiz)
            
    def almayi_istediklerimden_hisse_sil(self):
        self.cursor.execute("SELECT * FROM istekteki_hisseler_listesi WHERE kullanici_ad=?",(self.aktif_kullanici))
        sonuc=self.cursor.fetchall()
        print("Silmeyi istediğiniz hisseler listesi aşağıdaki gibidir.")
        print(sonuc)
        while True:
            try:
                silmek=int(input("Lütfen silmek istediğiniz ürünün numarasını giriniz:"))
                self.cursor.execute("SELECT * FROM istekteki_hisseler_listesi WHERE kullanici_ad=? AND rowid=?",(self.aktif_kullanici,silmek))
                secim=self.cursor.fetchall()
                if not secim:
                    print("Lütfen varolan bir sayı giriniz!")
                break
            except ValueError:
                print("Lütfen varolan bir sayı giriniz!")    
        self.cursor.execute("DELETE FROM istekteki_hisseler_listesi WHERE kullanici_ad=? AND rowid=?",(self.aktif_kullanici,silmek))
        self.connect.commit()
        print("İşlem Gerçekleşmiştir.")
        self.en_sondaki_cikis_sansi()

    def izleme_takip_kriterleri(self):
        pass

    def son_uyarilarim(self):
        self.cursor.execute("SELECT kullanici_ad, hisse_ad, FROM kullanicilar WHERE kullanici_ad=?",(self.aktif_kullanici,))
        sonuc=self.cursor.fetchall()
        for i in sonuc:
            hisse_kodu=i[1]
            self.cursor.execute("SELECT sinyal_turu, eski_sonuc, yeni_sonuc, skor, tarih FROM uyari_gecmisi WHERE hisse_ad=? ORDER BY tarih DESC LIMIT 10",(hisse_kodu,))
            uyari_sonuclari=self.cursor.fetchall()
            print("{} Hissesine Ait Uyarılar:".format(hisse_kodu))
            print(uyari_sonuclari)
    def son_haberler(self):
        self.sadece_almak_istenen_hisseler_haberleri()
        self.sadece_portfoy_haberleri()

    def sadece_portfoy_haberleri(self):
        self.cursor.execute("SELECT hisse_ad FROM borsa_kullanicilar_durum_takibi WHERE kullanici_ad=?",(self.aktif_kullanici,))
        sonuc=self.cursor.fetchall()
        for i in sonuc:
            hisse_kodu=i[0]
            hisse=yf.Ticker(hisse_kodu)
            haberler=hisse.news
            print("{} Hissesine Ait Haberler:".format(hisse_kodu))
            print(haberler)
        
    def sadece_almak_istenen_hisseler_haberleri(self):
        self.cursor.execute("SELECT istekteki_hisse_ad FROM istekteki_hisseler_listesi WHERE kullanici_ad=?",(self.aktif_kullanici,))
        sonuc=self.cursor.fetchall()
        for i in sonuc:
            hisse_kodu=i[0]
            hisse=yf.Ticker(hisse_kodu)
            haberler=hisse.news
            print("{} Hissesine Ait Haberler:".format(hisse_kodu))
            print(haberler)

    def genel_ayarlar(self):
        self.bildirim_ayarlari()
        self.tarama_ayarlari()
    
    def tarama_ayarlari(self):
        self.tarama_yapma_araligi()
        self.para_birimi_degistirme()
    
    def bildirim_ayarlari(self):
        self.telegram_ac_kapa()
        self.gunde_kac_kez_uyari()
        self.sessiz_saatler()
        self.siklik()

    def telegram_ac_kapa(self):
        pass
    
    def tarama_yapma_araligi(self):
        pass

    def para_birimi_degistirme(self):
        pass
    
    def gunde_kac_kez_uyari(self):
        pass

    def siklik(self):
        pass

    def sessiz_saatler(self):
        pass

    def en_sondaki_cikis_sansi(self):
        while True:
            cikis=input("Borsa botu ana menüsüne dönmek için 1'e,\nBorsa botundan tamamen çıkmak için 2'ye tıklayınız:")
            if cikis=="1": 
                self.menu_borsa_islemleri()
                break
            if cikis=="2":
                self.cikis_yap()
                break
            else:
                print("Lütfen 1'e veya 2'ye tıklayınız.")

    def cikis_yap(self):
        print("Borsa sisteminden çıkılıyor.")
        self.connect.close()
        self.durum=False

    def connect_db(self):
        self.connect= sqlite3.connect("borsa_kullanicilar.db")
        self.cursor= self.connect.cursor()
    