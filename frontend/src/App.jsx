import React, { useState } from 'react';
import { Zap, Settings, ArrowUpRight, Radar, X, Info, Activity, Package, Map } from 'lucide-react';

export default function App() {
  const [systemId, setSystemId] = useState(30000142);
  const [maxJumps, setMaxJumps] = useState(15);
  const [acc, setAcc] = useState(5);
  const [brk, setBrk] = useState(5);
  const [cargo, setCargo] = useState(1000);
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [selected, setSelected] = useState(null);

  const fUnit = (n) => new Intl.NumberFormat('tr-TR', { minimumFractionDigits: 2 }).format(n) + " ISK";
  const fTotal = (n) => new Intl.NumberFormat('tr-TR', { maximumFractionDigits: 0 }).format(n) + " ISK";

  const handleScan = async () => {
    setLoading(true);
    try {
      const q = new URLSearchParams({ current_system_id: systemId, max_jumps: maxJumps, acc: acc, brk: brk, cargo_m3: cargo });
      const res = await fetch(`http://localhost:8000/api/v1/market/radar?${q}`);
      const data = await res.json();
      setResults(data.opportunities || []);
    } catch (e) { alert("Sistem Hatası: Backend bağlantısı başarısız!"); }
    finally { setLoading(false); }
  };

  return (
    <div className="flex h-screen bg-[#020617] text-slate-300 overflow-hidden font-sans">
      {/* SIDEBAR */}
      <aside className="w-72 bg-[#0F172A] border-r border-slate-800 p-6 flex flex-col shadow-2xl z-20">
        <div className="flex items-center gap-3 mb-10 px-2 pt-4">
          <div className="w-9 h-9 bg-cyan-600 rounded-xl flex items-center justify-center shadow-lg shadow-cyan-500/20"><Zap className="text-white" fill="white" size={18}/></div>
          <span className="text-lg font-black text-white uppercase tracking-tighter">Eve Radar</span>
        </div>
        <div className="space-y-6 bg-[#1E293B]/50 p-5 rounded-[2rem] border border-slate-800 shadow-inner overflow-y-auto">
          <div className="space-y-1.5">
            <label className="text-[10px] text-slate-500 uppercase font-black tracking-widest px-1 italic">Kapasite (m³)</label>
            <input type="number" value={cargo} onChange={(e)=>setCargo(e.target.value)} className="w-full bg-[#020617] border border-slate-800 p-3.5 rounded-2xl text-white font-mono text-xs focus:border-cyan-500 outline-none" />
          </div>
          <div className="space-y-4">
            <div><p className="flex justify-between text-[10px] font-bold mb-1 uppercase text-slate-400">Accounting ({acc})</p><input type="range" min="0" max="5" value={acc} onChange={(e)=>setAcc(e.target.value)} className="w-full h-1 bg-slate-800 accent-emerald-500" /></div>
            <div><p className="flex justify-between text-[10px] font-bold mb-1 uppercase text-slate-400">Broker ({brk})</p><input type="range" min="0" max="5" value={brk} onChange={(e)=>setBrk(e.target.value)} className="w-full h-1 bg-slate-800 accent-cyan-500" /></div>
            <div><p className="flex justify-between text-[10px] font-bold mb-1 uppercase text-slate-400">Menzil ({maxJumps} J)</p><input type="range" min="1" max="50" value={maxJumps} onChange={(e)=>setMaxJumps(e.target.value)} className="w-full h-1 bg-slate-800 accent-blue-500" /></div>
          </div>
          <div className="space-y-1.5 pt-2 border-t border-slate-800/50">
            <label className="text-[10px] text-slate-500 uppercase font-black px-1 tracking-widest italic">Mevcut Sistem ID</label>
            <input type="number" value={systemId} onChange={(e)=>setSystemId(e.target.value)} className="w-full bg-[#020617] border border-slate-800 p-3 rounded-xl text-cyan-500 font-mono text-xs focus:border-cyan-500 outline-none shadow-xl" />
          </div>
          <button onClick={handleScan} disabled={loading} className="w-full py-4 bg-cyan-600 hover:bg-cyan-500 text-white font-black rounded-2xl shadow-lg uppercase text-[10px] tracking-widest transition-all active:scale-[0.98]">
            {loading ? "Taranıyor..." : "Radar'ı Başlat"}
          </button>
        </div>
      </aside>

      {/* MAIN VIEW */}
      <main className="flex-1 overflow-y-auto p-12 bg-[#020617] scroll-smooth">
        <header className="mb-10 flex justify-between items-end">
          <div>
            <h1 className="text-5xl font-black text-white tracking-tighter uppercase leading-none italic">Market Intelligence</h1>
            <div className="flex gap-4 mt-4">
              <span className="px-3 py-1 bg-slate-900 border border-slate-800 rounded-full text-[9px] font-mono text-slate-500 uppercase flex items-center gap-2"><Activity size={12} className="text-emerald-500 animate-pulse"/> API: ONLINE</span>
              <span className="px-3 py-1 bg-slate-900 border border-slate-800 rounded-full text-[9px] font-mono text-slate-500 uppercase flex items-center gap-2"><Package size={12} className="text-blue-500"/> 100+ OBJECTS</span>
            </div>
          </div>
        </header>

        {results.length === 0 && !loading ? (
          <div className="h-[50vh] flex flex-col items-center justify-center border-2 border-dashed border-slate-800/50 rounded-[3rem] opacity-20 text-slate-500 uppercase tracking-widest font-black"><Radar size={64} className="mb-4" /> Sinyal Bekleniyor...</div>
        ) : (
          <div className="grid grid-cols-1 xl:grid-cols-2 gap-8">
            {results.map((item, idx) => (
              <div key={idx} className="group bg-[#0F172A]/80 border border-slate-800 p-8 rounded-[3rem] shadow-2xl transition-all hover:border-cyan-500/40 relative overflow-hidden">
                <div className="flex justify-between items-start mb-6 relative z-10">
                  <div className="flex gap-4">
                    <div className="relative">
                      <img src={item.icon_url} className="w-14 h-14 bg-black rounded-2xl border border-slate-800 p-2" />
                      <div className="absolute -bottom-1 -right-1 bg-cyan-600 text-[8px] font-black px-1.5 py-0.5 rounded border border-slate-950 text-white whitespace-nowrap">{item.total_m3} m³</div>
                    </div>
                    <div>
                      <h3 className="text-2xl font-black text-white group-hover:text-cyan-400 transition-colors tracking-tighter leading-none mb-2 uppercase italic">{item.item_name}</h3>
                      <div className="flex items-center gap-2">
                        <span className="text-[9px] bg-emerald-500/20 text-emerald-400 px-2.5 py-0.5 rounded font-black uppercase tracking-widest border border-emerald-500/10 shadow-lg">ROI %{item.financials.roi.toFixed(1)}</span>
                        <span className="text-[9px] text-slate-500 font-mono font-bold tracking-widest">{item.trade_volume.toLocaleString()} Units</span>
                      </div>
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="text-3xl font-black text-white opacity-20 group-hover:opacity-100 transition-opacity leading-none">{item.opportunity_score}</div>
                    <p className="text-[9px] text-slate-600 font-black uppercase mt-1 tracking-widest">Score</p>
                  </div>
                </div>

                <div className="bg-slate-950/40 p-4 rounded-3xl border border-slate-800/50 mb-6 space-y-3">
                   <div className="grid grid-cols-2 gap-3">
                      <div className="text-center p-3 bg-slate-900/50 rounded-2xl border border-slate-800/30">
                        <p className="text-[7px] text-slate-500 uppercase font-black tracking-widest mb-1.5 text-left px-1 italic">Yükleme (Buy)</p>
                        <p className="text-[11px] font-black text-white uppercase truncate">{item.logistics.buy_at}</p>
                        <div className="mt-1.5 pt-1 border-t border-slate-800 flex justify-between px-1 items-center">
                          <span className="text-[8px] text-slate-600 font-mono">ID:{item.logistics.buy_id}</span>
                          <span className="text-[10px] text-cyan-500 font-black tracking-tighter">{item.logistics.dist_to_buy} J</span>
                        </div>
                      </div>
                      <div className="text-center p-3 bg-slate-900/50 rounded-2xl border border-slate-800/30">
                        <p className="text-[7px] text-slate-500 uppercase font-black tracking-widest mb-1.5 text-left px-1 italic">Teslimat (Sell)</p>
                        <p className="text-[11px] font-black text-white uppercase truncate">{item.logistics.sell_at}</p>
                        <div className="mt-1.5 pt-1 border-t border-slate-800 flex justify-between px-1 items-center">
                          <span className="text-[8px] text-slate-600 font-mono">ID:{item.logistics.sell_id}</span>
                          <span className="text-[10px] text-emerald-500 font-black tracking-tighter">{item.logistics.dist_to_sell} J</span>
                        </div>
                      </div>
                   </div>
                   <p className="text-[10px] font-black text-cyan-500/50 text-center uppercase tracking-[0.4em]">Sefer Toplam: {item.logistics.jumps} Atlayış</p>
                </div>

                <div className="flex justify-between items-center p-6 bg-gradient-to-r from-cyan-600 to-blue-700 rounded-[2.5rem] shadow-xl shadow-cyan-950/20">
                  <div>
                    <p className="text-[9px] text-cyan-100 font-bold uppercase mb-1 opacity-70 tracking-widest italic">Tahmini Sefer Kari</p>
                    <p className="text-2xl font-black text-white tracking-tighter leading-none">{fTotal(item.financials.total_net_profit)}</p>
                  </div>
                  <button onClick={() => setSelected(item)} className="w-12 h-12 bg-white/10 rounded-2xl flex items-center justify-center text-white hover:bg-white/20 transition-all active:scale-95 border border-white/10 shadow-inner">
                    <Info size={24}/>
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </main>

      {/* DETAIL MODAL */}
      {selected && (
        <div className="fixed inset-0 bg-black/95 backdrop-blur-2xl z-50 flex items-center justify-center p-6 animate-in fade-in duration-300">
          <div className="bg-[#0F172A] border border-slate-800 w-full max-w-xl rounded-[4rem] p-12 relative shadow-2xl shadow-cyan-900/10">
            <button onClick={() => setSelected(null)} className="absolute top-10 right-10 text-slate-500 hover:text-white transition-all"><X size={32}/></button>
            <div className="flex items-center gap-8 mb-10 pb-8 border-b border-slate-800">
               <img src={selected.icon_url} className="w-20 h-20 bg-black rounded-[2.5rem] border border-slate-800 p-5 shadow-2xl" />
               <div>
                 <h2 className="text-4xl font-black text-white tracking-tighter uppercase italic leading-none">{selected.item_name}</h2>
                 <p className="text-cyan-500 font-mono text-[10px] uppercase tracking-[0.4em] font-black mt-2">Lojistik Analiz Raporu v3.5</p>
               </div>
            </div>
            <div className="grid grid-cols-1 gap-4 mb-8 bg-slate-950/50 p-8 rounded-[3rem] border border-slate-800 font-mono text-xs shadow-inner">
               <div className="flex justify-between py-2 border-b border-slate-800/30 text-slate-400 uppercase font-black italic"><span>Yükleme</span> <span className="text-cyan-400 font-black">{selected.logistics.buy_at} ({selected.logistics.buy_id})</span></div>
               <div className="flex justify-between py-2 border-b border-slate-800/30 text-slate-400 uppercase font-black italic"><span>Teslimat</span> <span className="text-emerald-400 font-black">{selected.logistics.sell_at} ({selected.logistics.sell_id})</span></div>
               <div className="flex justify-between py-2 border-b border-slate-800/30"><span>Birim Net Kar</span> <span className="text-emerald-400 font-bold">{fUnit(selected.financials.unit_profit)}</span></div>
               <div className="flex justify-between py-2 border-b border-slate-800/30"><span>Operasyon Hacmi</span> <span className="text-blue-400 font-bold">{selected.total_m3} m³</span></div>
               <div className="flex justify-between text-emerald-400 font-black text-3xl pt-5 mt-4 uppercase tracking-tighter border-t-2 border-emerald-500/20"><span>NET KAZANÇ</span> <span>{fTotal(selected.financials.total_net_profit)}</span></div>
            </div>
            <p className="text-center text-[9px] text-slate-500 uppercase tracking-[0.5em] font-black opacity-30 italic">Nav Computer: Total {selected.logistics.jumps} jumps calculated</p>
          </div>
        </div>
      )}
    </div>
  );
}