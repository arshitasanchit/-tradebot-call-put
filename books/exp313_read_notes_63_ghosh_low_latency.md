# BOOK 63 — ghosh_low_latency_cpp = Sourav Ghosh, "Building Low Latency Applications with C++" (Packt, 2023, C++20/Linux/GCC 11.3)

- Source: books/ghosh_low_latency_cpp.pdf → ghosh_low_latency_cpp_fulltext.txt (17,337 lines, 12 chapters)
- Status: READ_COMPLETE_EXP313 — zero-miss stride read (coverage chunks: 1-560 TOC/preface, 560-1400, 1400-2500, Ch1 latency metrics 700-920, 3300-3500 multithreading/compiler opts, 4500-4700 LFQueue, component greps Ch5-10 (matching engine, FIFO sequencer, protocols, MarketMaker/LiquidityTaker/FeatureEngine/PositionKeeper), 13628-13736 order gateway loops, 14170-14310 RDTSC measurement, 15600-15900 logger benchmark, index tail 16700-17337)

## Structure
Ch1 Low-Latency C++ intro; Ch2 Common LL applications (video streaming, ad-tech, matching engines); Ch3 C++ concepts for LL (branching, threading, compiler opts); Ch4 Building blocks (MemPool, Logger, LFQueue); Ch5 Trading ecosystem design; Ch6 C++ Matching Engine + limit order book; Ch7 Communicating with Market Participants (UDP multicast, order gateways); Ch8 Market data processing + order sending; Ch9 Trading algorithm building blocks (FeatureEngine, PositionKeeper, OrderManager, TradingEngine); Ch10 Market Making + Liquidity Taking algorithms; Ch11 Instrumentation + performance measurement (RDTSC); Ch12 Analyzing + optimizing performance.

## TORCH entries

#63-1 [T] Latency definitions: latency = task-start to task-finish delay; RTT = round trip; TICK-TO-TRADE (TTT) = market-data packet hits trading server → order request on the wire (read, process, signal, order generation, socket write). TTT is THE electronic trading metric. Latency metric priorities differ by domain: autonomous vehicles care about PEAK latency; trading cares about MEAN + LOW VARIANCE; video streaming cares about throughput over variance.

#63-2 [T] Hardware latency ladder: regular C++ microseconds → FPGA sub-1-microsecond (re-programmable chips) → kernel bypass NICs (Solarflare OpenOnload) skipping the OS network stack; switch latencies tens-to-hundreds of nanoseconds. Trading LL target: hundreds of microseconds glass-to-glass equivalent.

#63-3 [T] Cross-domain LL lessons from video streaming (glass-to-glass path): capture → encode → transmit → CDN → decode → render; segment buffering (2-10s segments = inherent latency floor), jitter buffers, ABR. Analogies for trading: buffering = batching cost, jitter buffer = reordering logic, protocol choice = transport design. Measurement: timestamp at source + synchronized clocks = the only rigorous way.

#63-4 [T] C++ low-latency techniques (Ch3): minimize branching (branch misprediction = pipeline flush; refactor enum Side BUY=1/SELL=-1 to array-index arithmetic instead of if/else), loop unrolling, inlining, branch-prediction hints, PGO-style common-path optimization (optimize the hot path even at cost of cold path).

#63-5 [T] Multithreading rules: thread pools not thread spawning (start/stop costs); context switches are catastrophic (state save/load, cache misses, pipeline stalls); locks/mutexes = context-switch generators; volatile disables compiler optimizations; threads sharing cache lines invalidate each other's caches (false sharing) — keep shared data minimal, prefer thread-local stacks.

#63-6 [T] THE BUILDING BLOCKS (Ch4): (a) MemPool — pre-allocated object pool, no runtime malloc, blocks tracked free/allocated, ASSERTs compiled out in release via NDEBUG; (b) Logger — lock-free, benchmarked at 25,757 → 466 clock cycles per operation after optimization (~50× speedup via lock-free buffering + avoiding string ops in hot path); (c) LFQueue — SPSC lock-free FIFO using std::vector storage + std::atomic next_write_index_/next_read_index_/num_elements_, two-phase write (getNextToWriteTo pointer → updateWriteIndex) so large objects don't need full copies and races are easy to reason about.

#63-7 [T] std::atomic = thread-safe read/update/write without locks while preserving operation order; SPSC queues are the simple case; MPMC needs much more complexity (deferred to Developing High-Frequency Trading Systems, same author).

#63-8 [T] Matching engine (Ch6): builds the limit order book, matches buy vs sell by PRICE-TIME priority — same side/price orders queue FIFO by arrival; FIFO is one matching algorithm among many (Pro Rata, hybrids — exchanges differ; the book implements FIFO only). New aggressive orders sweep the book; passive orders rest in price-level queues (OrderId=8 behind earlier orders at same price).

#63-9 [T] FIFO sequencer: client requests processed in EXACT arrival order at exchange infrastructure — fairness infrastructure, separate from the matching engine itself.

#63-10 [T] Exchange ↔ participant protocols (Ch7-8): market data published via UDP multicast (snapshot stream + incremental stream; consumer synchronizes the two on startup and after packet drops); order entry via dedicated order server/gateway (TCP-style reliability); binary encoders/decoders per protocol; the participant's Market Data Consumer has decoder + snapshot/incremental synchronizer + book builder.

#63-11 [T] Trading algorithm components (Ch9): FeatureEngine (computes market features from book events: trade events, book deltas, price trends), PositionKeeper (position/PnL tracking), OrderManager (order state machine, timeouts, order IDs), TradingEngine (glues signal generation to order management); order responses and market data both arrive with tens-to-thousands-of-microseconds latencies — strategies must handle stale responses.

#63-12 [T] MarketMaker vs LiquidityTaker (Ch10): MM quotes both sides, earns spread, manages inventory risk, cares about FIFO queue position at price levels (priority = queue position at a price level is a first-class feature); LT takes liquidity aggressively, crosses spread, cares about immediate fill probability. MM queue-position awareness is the microstructure edge the book emphasizes.

#63-13 [T] RDTSC performance measurement (Ch11): x86 read-time-stamp-counter for cycle-accurate in-process latency measurement; LOG-tagged %RDTSC macros wrap hot sections; limitations: out-of-order execution, CPU migration, frequency scaling make RDTSC approximate — calibrate and treat as relative. Every component instrumented: market data publisher, order server, matching engine, market data consumer, order gateway, trading engine.

#63-14 [T] Optimization workflow (Ch12): measure → analyze → optimize → re-measure. Concrete wins: logger 50× (lock-free + release-build trimming of ASSERTs via NDEBUG), release-build flags, avoiding heap allocation in hot paths (MemPool everywhere), avoiding locking, minimizing syscalls. Sleep-time 20μs pacing between order requests in client scripts.

#63-15 [T] Full-system integration: run_exchange_and_clients.sh ties matching engine + market data publisher + order server + multiple client trading engines end-to-end; measured latencies reported per component — the book's deliverable is a complete, measurable, open-source trading stack (github.com/PacktPublishing/Building-Low-Latency-Applications-with-CPP).

## 10 takeaways
1. TTT (tick-to-trade) is the canonical trading latency metric; mean + variance matter more than peak in trading (opposite of avionics).
2. The LL C++ stack is: no locks (SPSC atomics), no runtime allocation (MemPool), no hidden syscalls (pinned threads, busy loops), no branches in hot paths.
3. Two-phase lock-free queue writes (get slot → publish index) are the simplest correct SPSC pattern.
4. Matching = price-time FIFO at each price level; queue POSITION at a level is a tradeable feature for market makers.
5. Snapshot + incremental multicast streams need explicit synchronization logic on startup and packet loss.
6. Instrument first: RDTSC-wrapped hot paths + per-component latency logs make optimization empirical, not guesswork; logger went 25,757 → 466 cycles by removing locks and release-only code.
7. False sharing across cache lines is a silent multi-thread killer — structure data per-thread.
8. Binary protocols + decoder/encoder pairs at both ends; every microsecond of parsing is a microsecond of TTT.
9. The exchange/particle component split (matching engine / order server / MD publisher / FeatureEngine / OrderManager) is a reusable blueprint for any trading system, even non-HFT.
10. Same-author trilogy: Learn Algorithmic Trading (Python strategies) → this book (C++ infrastructure) → Developing High-Frequency Trading Systems (kernel bypass, MPMC, advanced).

## Duplicates / cross-refs
- Companion to BOOK 62 (learn_algotrading_python) — same co-author Sourav Ghosh; that book's architecture (components + deques) is the Python prototype of this book's C++ system.
- Matching engine/queue-position material deepens Harris Trading and Exchanges microstructure (read earlier).
- RDTSC/performance discipline parallels exp313's own verify-with-evidence rule.
