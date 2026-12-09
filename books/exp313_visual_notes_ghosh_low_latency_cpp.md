# exp313 VISUAL SWEEP — BOOK 5: ghosh_low_latency_cpp (Sourav Ghosh, "Building Low Latency Applications with C++", Packt 1st ed, 507 pages)

Universal Mantra TORCH visual layer — embedded-raster pass (49/49 charts, 13 contact sheets cs2_00–12).
Vector-drawn figures = page-render pipeline (next turn, Kissell pattern).

## Sheet-wise coverage (49 rasters)

| Sheet | Figures | Content |
|---|---|---|
| cs2_00 | 4 | Book cover; client-server packet timing (T1–T4 timestamps = latency anatomy); C++ history timeline 1979–2018; video encode/transport/decode pipeline (end-to-end delay budget analogy) |
| cs2_01 | 2 | Latency spectrum + use cases (HTTP 45s → near-real-time 1s: streaming/conference/device-control classes); hierarchical end-to-end latency breakdown (peripheral → PC → display, each hop named) |
| cs2_02 | 4 | Memory-layout diagrams: `is_free_or_in_use_vector`, `T object_` vector, combined `{is_free, T}` vector (allocation-tracking pattern); exchange interaction architecture (MD Publisher + Matching Engine + Order Gateway + lock-free queues, UDP/TCP); threaded variant |
| cs2_03 | 4 | Market-updates Venn (market state/instrument/trade/stats ⊂ order updates = add/modify/delete); exchange MD-publishing block diagram (encoder + snapshot synthesizer + incremental/snapshot streams over UDP); order-gateway block diagram (decoder/encoder + FIFO sequencer + TCP connection manager); participant MD-consumer diagram |
| cs2_04 | 4 | Participant trading-engine/order-gateway-client (lock-free queues + TCP conn manager); RISK-MANAGEMENT components list (max order qty, max/worst-case desk position, max realized+unrealized losses, max algo volume, rate-based: orders/trades/realized-losses per period); detailed participant internals (Feature Engine → Trading Strategy → Order Manager + Risk Manager + LOB); MEOrder data structures (OrdersAtPriceHashMap, OrderHashMap, head-of-bids/asks) |
| cs2_05 | 4 | Exchange architecture (LOB at center); LOB snapshot (bids/asks by price-level, MEOrder qty/prio/MOID); order-gateway architecture; MD-publishing architecture |
| cs2_06 | 1 | Full trading-system architecture composite (threads + queues + market data + order flow end-to-end) |
| cs2_07 | 4 | HashMap+linked-list order management (PREV/NEXT pointers); participant communication; full MD+order processing stack (Consumer→Feature→OrderMgr→PositionKeeper→RiskMgr→LOB); detailed view |
| cs2_08 | 2 | Complete system architecture ×2 perspectives (exchange + participant, all components + UDP incremental/snapshot + TCP flows) |
| cs2_09 | 4 | System data flow; 3 PERFORMANCE GRAPHS: MEOrderBook.removeOrder µs (spiky vs mean), FIFOSequencer.sequenceAndPublish µs, PositionKeeper.addFill µs — per-operation latency time-series with mean overlay |
| cs2_10 | 4 | 4 more performance graphs: PositionKeeper.updateBBO µs (high variance); OrderGateway_TCP_write→OrderServer_TCP_read ms (stable + occasional spikes); MarketDataPublisher_UDP_write→Consumer_UDP_read ms; (4th partially cropped) |
| cs2_11 | 3 | MatchingEngine LFQueue read/write µs (two-series latency graph); 2 SNAPSHOT sequence diagrams (START/CLEAR/ADD/END SNAPSHOT with SeqNum + OrderId per ticker) |
| cs2_12 | 1 | "Developing High-Frequency Trading Systems" cover (Donadio, Ghosh, Rossier) — companion-book pointer, not a figure |

## TORCH notes (loss-protection / system-knowledge fuel)

1. **Latency anatomy discipline**: T1–T4 packet timestamps + end-to-end breakdown (every hop named) — latency is MEASURED per hop, never assumed (mirrors house rule: engine is ground truth, scan estimates lie).
2. **Lock-free queues everywhere** — single-thread-per-role + queue handoff is the universal pattern (MD consumer / trading engine / order gateway client are SEPARATE threads).
3. **Risk manager is a first-class component** — pre-trade limits list (qty, position, losses, rate-based) = the exchange-side version of our bake-bar risk gates; rate-based measures = our density bar.
4. **LOB data structures**: hash-map + doubly-linked-list per price level (O(1) add/cancel) — order of operations, not prediction.
5. **Snapshot + incremental stream synchronization** — recovery path is designed BEFORE the crash (STATE/RESTORE pattern at exchange scale).
6. **Performance graphs show spikes against mean** — tail spikes are normal even in clean C++ components; p99/tail matters, mean lies (tail-heavy seekh echo).

## Status

- Raster pass: 49/49 ✅ (13 sheets)
- Vector-figure page-render pass: PENDING (next turn — Kissell pattern, 110dpi, 4-up)
- Universal Mantra baking (cells/gauntlet): DEFERRED per user order id 1a667869 — baking rounds baad me, ek book at a time
