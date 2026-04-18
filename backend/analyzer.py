import statistics
from typing import List, Dict
from models import MarketHistory

class MarketAnalyzer:
    """
    EVE Online ticaret fırsatlarını analiz eden ana matematik motoru.
    Z-Score ve Ağırlıklı Puanlama (Opportunity Score) sistemlerini içerir.
    """

    @staticmethod
    def calculate_net_profit(buy_price: float, sell_price: float, volume: int, 
                             accounting_level: int = 0, broker_level: int = 0) -> Dict[str, float]:
        """
        Karakter yeteneklerine (Skills) göre gerçek net kârı hesaplar.
        Varsayılan (Skill=0) vergi oranları EVE sunucularına göre: 
        Sales Tax: %8 (0.08), Broker Fee: %3 (0.03)
        """
        # Yeteneklere göre vergilerin düşürülmesi (Örnek formülasyon)
        sales_tax = max(0.0, 0.08 - (0.0089 * accounting_level))
        broker_fee = max(0.0, 0.03 - (0.003 * broker_level))
        
        maliyet = (buy_price * volume) * (1 + broker_fee)
        gelir = (sell_price * volume) * (1 - (sales_tax + broker_fee))
        net_kar = gelir - maliyet
        
        # Lojistik hesaplamalar için kargo verimliliği hazırlığı
        return {
            "maliyet": maliyet,
            "gelir": gelir,
            "net_kar": net_kar,
            "roi_yuzde": (net_kar / maliyet) * 100 if maliyet > 0 else 0
        }

    @staticmethod
    def calculate_z_score(history: List[MarketHistory], current_price: float) -> Dict[str, any]:
        """
        Market Scam (Pazar Manipülasyonu) tespiti için Anomali Analizi.
        Geçmiş ortalama fiyatlara göre şu anki fiyatın ne kadar saptığını ölçer.
        """
        if len(history) < 3:
            return {"status": "Bilinmeyen", "z_score": 0, "risk": "Veri yetersiz"}

        # Geçmişteki ortalama fiyatların bir listesini çıkarıyoruz
        past_prices = [entry.average for entry in history]
        
        mean_price = statistics.mean(past_prices)
        std_dev = statistics.stdev(past_prices)

        # Eğer fiyat hiç değişmemişse standart sapma 0 olur, ZeroDivisionError'ı önlüyoruz
        if std_dev == 0:
            z_score = 0
        else:
            z_score = (current_price - mean_price) / std_dev

        # Z-Score risk değerlendirmesi (Master Design Document'a göre)
        if abs(z_score) < 1.5:
            risk = "Yeşil" # Stabil fiyat
        elif 1.5 <= abs(z_score) < 3.0:
            risk = "Sarı" # %30 civarı oynaklık
        else:
            risk = "Kırmızı" # %100+ sapma, olası scam (örneğin Margin Trading Scam)

        return {
            "z_score": round(z_score, 2),
            "risk_color": risk,
            "mean_price": round(mean_price, 2)
        }

    @staticmethod
    def calculate_opportunity_score(roi_percentage: float, daily_velocity: int, is_high_sec: bool) -> float:
        """
        Fırsatları sıralamak için kullanılan 0-100 arası ağırlıklı puanlama sistemi.
        %40 ROI, %40 Velocity, %20 Safety.
        """
        # 1. ROI Puanı (Maksimum %100 kârı tavan kabul edelim)
        roi_score = min(roi_percentage, 100.0) / 100.0
        
        # 2. Velocity Puanı (Günde 1000+ satış yapan ürünleri en hızlı kabul edelim)
        velocity_score = min(daily_velocity, 1000) / 1000.0
        
        # 3. Safety Puanı (High-sec ise 1.0 tam puan, Low/Null ise 0 puan)
        safety_score = 1.0 if is_high_sec else 0.0

        # Ağırlıkları uygulayarak 100 üzerinden final puanı (Opportunity Score)
        final_score = (roi_score * 40) + (velocity_score * 40) + (safety_score * 20)
        
        return round(final_score, 2)