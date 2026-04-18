import statistics
from typing import List, Dict, Optional, Set

class EVEMapRouter:
    """
    EVE Online stargate bağlantılarını (Graf yapısını) işleyen ve
    BFS algoritması ile en kısa rotayı hesaplayan motor.
    """

    def __init__(self, map_connections: Dict[int, Set[int]]):
        """
        map_connections: Her sistem ID'sini ve ona bağlı komşu sistem ID'lerinin
        setini (adjacency list) içeren sözlük.
        """
        self.map = map_connections

    def get_route(self, source_id: int, target_id: int) -> Dict[str, any]:
        """
        BFS algoritması kullanarak source'dan target'a en kısa rotayı bulur.
        Döner: {path: [ID listesi], jumps: int, safety_summary: "High-Sec"|"Dangerous"}
        """
        if source_id == target_id:
            return {"path": [source_id], "jumps": 0, "safety_summary": "High-Sec"}

        # BFS için gerekli yapılar
        # queue: Tarama yapılacak sistemler (source ile başlar)
        queue = [(source_id, [source_id])]
        # visited: Tekrar tarama yapmamak için ziyaret edilen sistemler
        visited = {source_id}

        while queue:
            current_system_id, current_path = queue.pop(0)

            # Komşuları tarayalım
            neighbors = self.map.get(current_system_id, set())
            for neighbor_id in neighbors:
                if neighbor_id == target_id:
                    # Hedef bulundu! Rota başarılı.
                    final_path = current_path + [neighbor_id]
                    jumps = len(final_path) - 1
                    # Güvenlik durumunu şimdilik statik High-Sec varsayalım (SDE gelince dinamikleşecek)
                    return {
                        "path": final_path,
                        "jumps": jumps,
                        "safety_summary": "High-Sec" if jumps < 10 else "Dangerous" # Örnek kural
                    }

                if neighbor_id not in visited:
                    visited.add(neighbor_id)
                    queue.append((neighbor_id, current_path + [neighbor_id]))

        # Rota bulunamadı (Farklı region'larda veya WH'te olabilirler)
        return {"path": [], "jumps": 999, "safety_summary": "Unknown"}

# --- MANTIK TESTİ İÇİN KÜÇÜK MOCK HARİTA VERİSİ ---
# Bu veri sadece Jita <-> Amarr arasındaki ana yolu içerir.
MOCK_MAP_DATA = {
    30000142: {30000144, 30000143}, # Jita connects to Perimeter, New Caldari
    30000144: {30000142, 30000138}, # Perimeter connects to Jita, Iyen-Oursta
    30000138: {30000144, 30000137}, # Iyen-Oursta connects to Perimeter, Kaaputenen
    30000137: {30000138, 30003491}, # Kaaputenen connects to Iyen-Oursta, Ashab
    30003491: {30000137, 30002187}, # Ashab connects to Kaaputenen, Amarr
    30002187: {30003491}            # Amarr connects to Ashab
}