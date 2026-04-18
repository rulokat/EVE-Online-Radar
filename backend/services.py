import httpx
from typing import Dict, List, Optional
from pydantic import ValidationError
import logging

# Önceki adımda oluşturduğumuz modelleri içe aktarıyoruz
from models import MarketOrder, MarketHistory

# Hataları izlemek için basit bir loglayıcı
logger = logging.getLogger(__name__)

class ESIClient:
    """
    EVE Swagger Interface (ESI) ile iletişim kuran asenkron HTTP İstemcisi.
    Ham veriyi çeker ve Pydantic modelleriyle filtreleyerek sisteme güvenli veri sağlar.
    """
    def __init__(self):
        self.base_url = "https://esi.evetech.net/latest"
        self.datasource = "tranquility" # Canlı sunucu

    async def get_names(self, ids: List[int]) -> Dict[int, str]:
        """ID listesini alır ve isim sözlüğü olarak döndürür."""
        if not ids: return {}
        url = f"{self.base_url}/universe/names/?datasource={self.datasource}"
        async with httpx.AsyncClient() as client:
            try:
                # ESI bu endpoint için POST ve ID listesi bekler
                response = await client.post(url, json=ids)
                data = response.json()
                return {item['id']: item['name'] for item in data}
            except: return {}
    
    async def get_region_orders(self, region_id: int, type_id: Optional[int] = None) -> List[MarketOrder]:
        """
        Belirli bir bölgedeki (Region) pazar siparişlerini çeker.
        Arbitraj ve Net Kâr hesaplamaları için kullanılacak.
        """
        url = f"{self.base_url}/markets/{region_id}/orders/?datasource={self.datasource}"
        if type_id:
            url += f"&type_id={type_id}"
            
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(url)
                response.raise_for_status() # 404 veya 500 gibi HTTP hatalarını yakalar
                raw_data = response.json()
                
                valid_orders = []
                for item in raw_data:
                    try:
                        # Gelen ham veriyi katı Pydantic modelimizden geçiriyoruz
                        order = MarketOrder(**item)
                        valid_orders.append(order)
                    except ValidationError as e:
                        # Bozuk veriyi sisteme sokmuyoruz, sadece logluyoruz
                        logger.warning(f"Geçersiz sipariş verisi atlandı. Order ID: {item.get('order_id', 'Bilinmiyor')}")
                        continue
                        
                return valid_orders
            
            except httpx.HTTPError as e:
                logger.error(f"ESI API bağlantı hatası (Orders): {e}")
                return []

    async def get_market_history(self, region_id: int, type_id: int) -> List[MarketHistory]:
        """
        Belirli bir ürünün bölgesel pazar geçmişini çeker.
        Z-Score (Scam tespiti) ve Velocity (Hız) hesaplamaları için kullanılacak.
        """
        url = f"{self.base_url}/markets/{region_id}/history/?datasource={self.datasource}&type_id={type_id}"
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(url)
                response.raise_for_status()
                raw_data = response.json()
                
                valid_history = []
                for item in raw_data:
                    try:
                        # Geçmiş verisini tarih ve fiyat doğrulamasıyla sisteme alıyoruz
                        history_entry = MarketHistory(**item)
                        valid_history.append(history_entry)
                    except ValidationError as e:
                        logger.warning(f"Geçersiz geçmiş verisi atlandı. Tarih: {item.get('date', 'Bilinmiyor')}")
                        continue
                        
                return valid_history
                
            except httpx.HTTPError as e:
                logger.error(f"ESI API bağlantı hatası (History): {e}")
                return []