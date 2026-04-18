import asyncio
import httpx
import json
import os
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, Any, List

# --- SYSTEM NAMES (Genişletilmiş) ---
SYSTEM_NAMES = {
    30000142: "Jita", 30000144: "Perimeter", 30000138: "Iyen-Oursta", 30000137: "Kaaputenen",
    30003491: "Ashab", 30002187: "Amarr", 30002659: "Dodixie", 30002510: "Rens", 30002053: "Hek",
    30000145: "New Caldari", 30000140: "Urlen", 30000136: "Niarja", 30000141: "Hykanima", 
    30002181: "Madirmadulu", 30002194: "Pashanier", 30000143: "New Caldari"
}

# --- MASSIVE ITEM DATABASE (100+ ITEMS) ---
ITEM_DB = {
    # MINERALS (8)
    34: ("Tritanium", 0.01), 35: ("Pyerite", 0.01), 36: ("Mexallon", 0.01), 37: ("Isogen", 0.01),
    38: ("Nocxium", 0.01), 39: ("Zydrine", 0.01), 40: ("Megacyte", 0.01), 11399: ("Morphite", 0.01),
    # ORES & CEVHERLER (14)
    1230: ("Veldspar", 0.1), 1228: ("Scordite", 0.15), 1224: ("Pyroxeres", 0.3), 1227: ("Omber", 0.6),
    1232: ("Kernite", 1.2), 1229: ("Jaspet", 2.0), 1231: ("Hemorphite", 3.0), 1226: ("Hedbergite", 3.0),
    1223: ("Gneiss", 5.0), 1225: ("Spodumain", 16.0), 11396: ("Mercoxit", 40.0), 1232: ("Dark Ochre", 8.0),
    # SALVAGE & T2 (25) - EN KARLI GRUP
    25588: ("Broken Drone Transceiver", 0.01), 25605: ("Damaged Neural Network", 0.01),
    25595: ("Contaminated Logic Circuit", 0.01), 25594: ("Contaminated Nanite", 0.01),
    25593: ("Contaminated Power Circuit", 0.01), 25600: ("Fried Interface Circuit", 0.01),
    25603: ("Malfunctioning Shield Emitter", 0.01), 25619: ("Burned Logic Circuit", 0.01),
    11530: ("Interface Circuit", 0.01), 11542: ("Power Circuit", 0.01), 11538: ("Logic Circuit", 0.01),
    11536: ("Enhanced Ward Console", 0.01), 25624: ("Charred Micro Circuit", 0.01),
    25625: ("Conductive Polymer", 0.01), 15331: ("Silicon Diborite", 0.01),
    # ICE & FUEL (10)
    16272: ("Heavy Water", 0.4), 16273: ("Liquid Ozone", 0.4), 16275: ("Oxygen Isotopes", 0.1),
    16274: ("Helium Isotopes", 0.1), 17887: ("Nitrogen Isotopes", 0.1), 17888: ("Hydrogen Isotopes", 0.1),
    16271: ("Strontium Clathrates", 3.0), 21096: ("Caldari Fuel Block", 5.0), 21097: ("Amarr Fuel Block", 5.0),
    # TRADE GOODS & PI (20)
    3683: ("Exotic Dancers", 1.0), 9848: ("Robotics", 1.0), 290: ("Spiced Wine", 1.0), 
    3828: ("Antibiotics", 1.0), 9836: ("Superconductors", 5.0), 9838: ("Coolant", 2.0), 
    9840: ("Consumer Electronics", 2.0), 9842: ("Enriched Uranium", 0.5), 3689: ("Mechanical Parts", 1.0),
    # AMMO & DRONES (15)
    44992: ("PLEX", 0.01), 40558: ("Large Skill Injector", 0.1), 40559: ("Skill Extractor", 0.1),
    218: ("Warrior I", 5.0), 245: ("Hobgoblin I", 5.0), 2488: ("Acolyte I", 5.0), 2203: ("Hornet I", 5.0),
    230: ("Antimatter Charge S", 0.01), 234: ("Antimatter Charge M", 0.02), 204: ("Iron Charge S", 0.01),
    # SHIPS (10)
    587: ("Rifter", 2500.0), 603: ("Merlin", 2500.0), 582: ("Executioner", 2500.0), 596: ("Incursus", 2500.0),
    654: ("Badger", 20000.0), 652: ("Tayra", 30000.0), 656: ("Wreathe", 20000.0), 650: ("Iteron Mark V", 20000.0),
    # GAS (8)
    30370: ("Fullerite-C50", 1.0), 30371: ("Fullerite-C60", 1.0), 30372: ("Fullerite-C70", 1.0),
    30373: ("Fullerite-C72", 2.0), 30374: ("Fullerite-C84", 2.0)
}

TARGET_ITEMS = list(ITEM_DB.keys())

class MarketAnalyzer:
    @staticmethod
    def calculate_net_profit(buy_price, sell_price, volume, accounting_level, broker_level):
        sales_tax = 0.08 * (1 - (float(accounting_level) * 0.11))
        broker_fee = 0.03 * (1 - (float(broker_level) * 0.10))
        total_tax_rate = sales_tax + broker_fee
        tax_per_unit = sell_price * total_tax_rate
        net_profit_per_unit = (sell_price - buy_price) - tax_per_unit
        return {"net_kar": net_profit_per_unit * volume, "roi": (net_profit_per_unit / buy_price * 100) if buy_price > 0 else 0, "birim_kar": net_profit_per_unit, "vergi": tax_per_unit * volume}

    @staticmethod
    def calculate_opportunity_score(roi, volume, jumps):
        if roi < 1.0: return 0
        score = (roi * 15) + (volume / 8000) - (jumps * 3)
        return max(0, min(round(score), 100))

# --- Navigation & App Setup (Aynı Mantık) ---
class EVEMapRouter:
    def __init__(self):
        self.map = {}
        if os.path.exists("map_data.json"):
            with open("map_data.json", "r") as f:
                data = json.load(f)
                self.map = {int(k): set(v) for k, v in data.items()}
    def get_route(self, start, end):
        if start == end: return 0
        queue, visited = [(start, [start])], {start}
        while queue:
            node, path = queue.pop(0)
            if node not in self.map: continue
            for next_node in self.map[node]:
                if next_node == end: return len(path)
                if next_node not in visited:
                    visited.add(next_node); queue.append((next_node, path + [next_node]))
        return 99

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
router = EVEMapRouter()

@app.get("/api/v1/market/radar")
async def market_radar(current_system_id: int = 30000142, max_jumps: int = 15, acc: int = 5, brk: int = 5, cargo_m3: float = 1000.0):
    # ESI API'yi yormamak için 100 item'ı asenkron toplayalım
    tasks = [process_item(10000002, tid, acc, brk, current_system_id, cargo_m3, max_jumps) for tid in TARGET_ITEMS]
    results = await asyncio.gather(*tasks)
    valid = [r["data"] for r in results if r["status"] == "success"]
    valid.sort(key=lambda x: x["opportunity_score"], reverse=True)
    return {"opportunities": valid}

async def process_item(region_id, type_id, acc, brk, player_loc, cargo_m3, max_jumps):
    try:
        async with httpx.AsyncClient() as client:
            o_res = await client.get(f"https://esi.evetech.net/latest/markets/{region_id}/orders/?type_id={type_id}", timeout=15.0)
            if o_res.status_code != 200: return {"status": "error"}
            orders = o_res.json()
            buys = sorted([o for o in orders if o.get('is_buy_order')], key=lambda x: x['price'], reverse=True)[:30]
            sells = sorted([o for o in orders if not o.get('is_buy_order')], key=lambda x: x['price'])[:30]
            if not buys or not sells: return {"status": "error"}

            best_op = None
            item_name, unit_m3 = ITEM_DB.get(type_id, ("Unknown", 0.1))

            for s_ord in sells:
                for b_ord in buys:
                    d1 = router.get_route(player_loc, s_ord['system_id'])
                    d2 = router.get_route(s_ord['system_id'], b_ord['system_id'])
                    total_j = d1 + d2
                    if total_j <= max_jumps:
                        vol = min(s_ord['volume_remain'], b_ord['volume_remain'], int(float(cargo_m3) / unit_m3))
                        if vol <= 0: continue
                        prof = MarketAnalyzer.calculate_net_profit(s_ord['price'], b_ord['price'], vol, acc, brk)
                        if prof["net_kar"] > 1000:
                            score = MarketAnalyzer.calculate_opportunity_score(prof["roi"], vol, total_j)
                            if best_op is None or score > best_op["opportunity_score"]:
                                best_op = {
                                    "type_id": type_id, "item_name": item_name, "icon_url": f"https://images.evetech.net/types/{type_id}/icon",
                                    "trade_volume": vol, "total_m3": round(vol * unit_m3, 2),
                                    "financials": {"unit_buy": s_ord['price'], "unit_sell": b_ord['price'], "unit_profit": prof["birim_kar"], "total_net_profit": prof["net_kar"], "tax_paid": prof["vergi"], "roi": prof["roi"]},
                                    "logistics": {"jumps": total_j, "dist_to_buy": d1, "dist_to_sell": d2, "buy_at": SYSTEM_NAMES.get(s_ord['system_id'], f"Sys:{s_ord['system_id']}"), "buy_id": s_ord['system_id'], "sell_at": SYSTEM_NAMES.get(b_ord['system_id'], f"Sys:{b_ord['system_id']}"), "sell_id": b_ord['system_id']},
                                    "opportunity_score": score
                                }
            return {"status": "success", "data": best_op} if best_op else {"status": "error"}
    except: return {"status": "error"}