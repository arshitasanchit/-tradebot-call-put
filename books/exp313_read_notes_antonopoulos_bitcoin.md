# EXP313 READ NOTES — BOOK 49: antonopoulos_bitcoin_fulltext.txt

**Book:** Andreas M. Antonopoulos, "Mastering Bitcoin: Programming the Open Blockchain", 2nd ed., O'Reilly 2017
**File:** books/antonopoulos_bitcoin_fulltext.txt — 13,857 lines
**Read status:** READ_COMPLETE — 18 chunks, zero-miss (1-1400 prior session; 1401-13857 this session)
**TORCH:** #49-1..#49-473 (473 entries) + 10 Trade2 takeaways (#49-T1..T10)
**Scratch:** books/exp313_scratch_antonopoulos_bitcoin.md

## BOOK MAP (structure read in full)
- Preface, TOC, Quick Glossary (key terms: confirmations, consensus, difficulty, double-spend, ECDSA, extra nonce, fork, genesis, hashlock, HD, HTLC, KYC, LevelDB, Lightning, locktime, mempool, merkle root, miner, multisig, nonce, off-chain, OP_RETURN, orphan, output, P2PKH, P2SH, P2WPKH/WSH, paper wallet, payment channel, pooled mining, PoW, reward, RIPEMD160, satoshi, Script, SHA, SPV, soft fork, stale block, timelocks, tx pool, Turing incompleteness, UTXO, wallet, WIF)
- Ch1 Introduction: history (2008 whitepaper, b-money/HashCash precursors), 7 user stories (Alice/Bob/Carol/Gopesh/Gabriel/Eugenia/Mohammed/Jing), wallet types, getting started
- Ch2 How Bitcoin Works: emergent trust, tx lifecycle (create->sign->propagate->mempool->block->confirmations), UTXO model, change outputs, fee=inputs-outputs, mining as decentralized clearing
- Ch3 Bitcoin Core: build from source, config, JSON-RPC, getrawtransaction/decoderawtransaction/getblock, block-summing example, client libraries
- Ch4 Keys & Addresses: CSPRNG key generation, secp256k1 math (curve over Fp, point addition, generator G), public key K=kG, addresses via RIPEMD160(SHA256(K)), Base58Check versioning, WIF formats, compressed keys, BIP-38 encryption, P2SH, vanity addresses, paper wallets
- Ch5 Wallets: JBOK vs deterministic, BIP-39 mnemonics (entropy->12-24 words, PBKDF2 2048 rounds, passphrase), BIP-32 HD derivation (chain code, CKD, xprv/xpub), hardened derivation firewall, BIP-43/44 paths, xpub-only deployments
- Ch6 Transactions: output/input anatomy, serialization, UTXO set as state, fee market (per-kilobyte, minrelaytxfee), Script stack execution, P2PKH walkthrough, ECDSA math (R,S; k-reuse danger; RFC 6979), DER encoding, SIGHASH flags (ALL/NONE/SINGLE/ANYONECANPAY)
- Ch7 Advanced Transactions & Scripting: multisig M-of-N (CHECKMULTISIG off-by-one consensus bug), P2SH redeem scripts, OP_RETURN data, timelocks (nLockTime, CLTV BIP-65, nSequence/CSV BIP-68/112), Median-Time-Past, fee sniping defense, flow control, Mohammed's 3-path escrow script
- Ch8 Network: node types, SPV + bloom filters (BIP-37/111), node discovery (DNS seeds, hardcoded), handshake, initial block download, inv/getdata propagation, relay networks (FIBRE/Falcon), message structure, tx/orphan pools
- Ch9 Blockchain: block structure, 80-byte header fields, genesis block, merkle trees/proofs, block size/weight, testnet/segnet/regtest
- Ch10 Mining & Consensus: reward schedule, 21M cap geometric series, coinbase structure/maturity, difficulty target & bits encoding, retarget formula bounded 4x, forks (natural/soft/hard), BIP-9 signaling, UASF lesson, consensus software discipline
- Ch11 Bitcoin Security: root of trust, hardware wallets, cold storage, risk layering (hot <5%), backups/mnemonics, multisig governance, survivability/estate planning
- Ch12 Blockchain Applications: 15 building blocks, colored coins, Counterparty, payment channels, asymmetric revocable commitments, revocation keys, HTLCs, Lightning routing (Sphinx onion)
- Appendix A: full Satoshi whitepaper (incl. Poisson/Gambler's Ruin confirmation table)
- Appendix B: Script opcode tables; Appendix C: BIP table; Appendix D: Segregated Witness (P2WPKH/P2WSH, wtxid, BIP-143, fee incentives, Net-new-UTXO rule); Appendix E: Bitcore; Appendix F: pycoin ku/tx; Appendix G: bx commands
- Index, author bio, colophon — read to line 13,857

## RELEVANCE TO TRADE2
HIGH — system-design and mechanism-design goldmine:
1. UTXO state-transition doctrine -> derive views, don't store aggregates (#49-T1)
2. Probabilistic finality -> fill confidence as decay, not binary (#49-T2)
3. Bounded periodic adaptation (retarget model) -> safe parameter drift (#49-T3)
4. Complete accounting (change output) -> reconcile residuals to zero (#49-T4)
5. Size-based costs -> consolidate positions/operations (#49-T5)
6. Verify at authoritative layer -> data-source validation (#49-T6)
7. Asymmetric enforcement -> instant stops + re-entry lockouts (#49-T7)
8. Baseline quirk immutability -> consensus bugs are permanent (#49-T8)
9. Capital layering hot/cold/experimental (#49-T9)
10. Bounded, provably-terminating strategy logic (#49-T10)

## VERDICT
READ_COMPLETE — best mechanism-design read of the campaign so far alongside Nelson's systems books. Direct doctrine for Trade2's locked engine: adaptation bounds, layered capital, reconciliation discipline, termination guarantees. Campaign position: BOOK 49 of 50.

## TORCH ENTRIES (473 non-takeaway entries)
#49-1 Preface: 2011 first encounter "nerd money" -> whitepaper revelation of decentralized trust network.
#49-2 Cover leafcutter ant = emergent complexity from simple rules; central metaphor of the book.
#49-3 Code examples are real and runnable; addresses "burned"; DO NOT SEND MONEY warnings throughout.
#49-4 TOC: 12 chapters + appendices A-G (A=whitepaper, B=script ops, C=BIPs, D=segwit, E=Bitcore, F=pycoin, G=bx).
#49-5 Quick glossary: confirmations = blocks mined on top of tx's block; 6+ conventionally irrevocable.
#49-6 Consensus rules vs consensus: rules = validation criteria; consensus = emergent agreement across nodes.
#49-7 Difficulty retargets every 2,016 blocks to keep 10-min block cadence; adaptive mechanism design.
#49-8 Double-spend = spending same UTXO twice; the core problem bitcoin solves without central authority.
#49-9 ECDSA = Elliptic Curve Digital Signature Algorithm; used by OP_CHECKSIG family.
#49-10 Extra nonce: coinbase 2-100 bytes gives miners extra nonce space when 32-bit nonce exhausts.
#49-11 Fee relay floor: minrelaytxfee default; below it txs treated as zero-fee and may be dropped.
#49-12 Fork: chain divergence; hard fork = rule change that splits permanently; soft fork = forward-compatible tightening.
#49-13 Genesis block = block #0, statically encoded in every client; common ancestor of all blocks.
#49-14 Hashlock = condition "know preimage of hash H"; building block of HTLCs.
#49-15 HD protocol BIP-32: tree of keys from single seed; hardened vs normal derivation.
#49-16 HTLC = hash timelock contract: redeem with secret R before timeout else refund.
#49-17 KYC = identity verification at exchanges; friction between anonymity and regulation.
#49-18 LevelDB = Google's key-value store used by Bitcoin Core for blockchain metadata.
#49-19 Lightning = HTLCs + bi-directional channels; routes payments without opening channels to everyone.
#49-20 Locktime (nLockTime): block height if <500M, Unix timestamp if >500M; postdating a check.
#49-21 Mempool = per-node pool of unconfirmed txs; local perspective, varies node to node.
#49-22 Merkle root: single 32-byte hash summarizing all txs in block; enables SPV proofs.
#49-23 Miner = node competing in PoW; validates, aggregates, and secures the ledger.
#49-24 Multisig M-of-N: M signatures from N keys; up to 15 keys standard.
#49-25 Nonce = 32-bit counter in block header; incremented to find hash < target.
#49-26 Off-chain = state exchanged outside blockchain, settled later in batch (channels).
#49-27 OP_RETURN = provably unspendable output carrying up to 80 bytes of data; no UTXO bloat.
#49-28 Orphan block/tx = arrives before its parent; held in orphan pool until parent arrives.
#49-29 Output (TxOut) = value in satoshis + locking script; indivisible unit of value.
#49-30 P2PKH = pay-to-public-key-hash; standard "1"-address payment.
#49-31 P2SH = pay-to-script-hash; "3" addresses; complexity shifts from sender to spender.
#49-32 P2WPKH/P2WSH = segwit witness programs; version 0 + 20/32-byte hash.
#49-33 Paper wallet = printed keys; cold storage when generated offline.
#49-34 Payment channel = 2 on-chain txs (fund + settle), unlimited off-chain commitments between.
#49-35 Pooled mining = shares of easier target; proportional reward distribution; reduces variance.
#49-36 PoW = find hash < target; asymmetric: hard to find, trivial to verify.
#49-37 Reward 12.5 BTC at book's time (2016 halving); halves every 210,000 blocks.
#49-38 RIPEMD160: 160-bit hash; combined with SHA256 for addresses: A = RIPEMD160(SHA256(K)).
#49-39 Satoshi = 0.00000001 BTC; smallest unit; total supply ~2.1e15 satoshis.
#49-40 Script = Forth-like, stack-based, NOT Turing-complete: no loops, predictable execution.
#49-41 SHA family: SHA256 for mining/addresses; double-SHA256 for block hashes and Base58Check checksums.
#49-42 SPV = lightweight verification via block headers + merkle proofs; 1000x smaller than full chain.
#49-43 Soft fork can only TIGHTEN rules (new txs valid under old rules too); never expand.
#49-44 Stale block = valid block not on main chain; kept as secondary chain in case it wins later.
#49-45 Timelocks: nLockTime (tx-level, absolute), CLTV (output-level, absolute), nSequence/CSV (relative).
#49-46 Transaction pool = unconfirmed txs; UTXO pool = confirmed unspent outputs (consensus state).
#49-47 Turing incompleteness is a security feature: prevents logic-bomb DoS in validation.
#49-48 UTXO = unspent transaction output; a wallet "balance" is the SUM of its spendable UTXOs.
#49-49 Wallet = keychain, NOT a coin-holder; coins live on the blockchain as UTXOs.
#49-50 WIF = wallet import format; Base58Check with version 0x80; K/L prefix = compressed.
#49-51 Ch1: bitcoin = concepts + technologies; coins exist only as records in transactions.
#49-52 Keys prove ownership; mining decentralizes currency issuance and clearing every 10 minutes.
#49-53 4 innovations: P2P network, blockchain ledger, consensus rules, PoW.
#49-54 Digital currencies before bitcoin all failed 3 questions: authenticity, double-spend, ownership; centralized ones died by litigation.
#49-55 History: 2008 whitepaper; b-money (Dai) + HashCash (Back) precursors; PoW = 10-min global "election".
#49-56 Network started Jan 2009; by 2016 >$35B market cap; $150M single tx.
#49-57 Satoshi withdrew April 2011; Bitcoin solves Byzantine Generals' Problem in open network.
#49-58 7 user stories anchor the book: Alice retail, Carol high-value art (51% risk), Bob cafe, Gopesh outsourcing, Gabriel store, Eugenia charity, Mohammed import/export, Jing mining.
#49-59 Wallet types by platform: desktop/mobile/web/hardware/paper; by autonomy: full-node >125GB, SPV, third-party API.
#49-60 Alice quick start: Mycelium wallet, address 1Cdid9KFAaatwczBwBttQcwXYCpvK8h7FK; new address per tx for privacy.
#49-61 Exchange rates: volume-weighted averages (Bitcoin Average, CoinCap, CME BRR); prices fluctuate per second.
#49-62 Joe sends Alice 0.10 BTC ($10 at $100/BTC); wallet constructs + signs tx; propagates in <1s.
#49-63 Unconfirmed = propagated but not in a block; average block = 10 min = "clearing".
#49-64 Ch2: trust in bitcoin is EMERGENT from interactions of participants, not granted by authority.
#49-65 Bitcoin system = users with wallets/keys + transactions propagating + miners producing consensus blockchain.
#49-66 Blockchain explorer = search engine for addresses/txs/blocks showing flows.
#49-67 Bob's Cafe payment request = QR-encoded bitcoin: URL with address, amount, label, message.
#49-68 Transactions = lines in a double-entry ledger; inputs = debits, outputs = credits; fee = implied difference.
#49-69 Tx chains: each input references a previous output; ownership chain Joe->Alice->Bob->Gopesh.
#49-70 Change output: inputs are indivisible like bills; pay 5, return 15 change to self (often NEW address for privacy).
#49-71 Common tx forms: 1-in/2-out (pay+change), many-in/1-out (consolidation), 1-in/many-out (payroll).
#49-72 Wallets can construct transactions OFFLINE: signing doesn't need network (like writing a check at home).
#49-73 Full-node wallet tracks ALL UTXOs; lightweight wallets track only their own; API queries (blockchain.info/unspent) as fallback.
#49-74 UTXO lookup returns txid, vout index, script, value in satoshis, confirmations.
#49-75 Output = script encumbrance: "payable to whoever presents signature from key matching this address."
#49-76 Fee = inputs - outputs, implicit, no field: 0.10 in, 0.015 + 0.0845 out => 0.0005 fee.
#49-77 Forgetting change output = accidental huge tip to miner; must account for all inputs.
#49-78 Alice's coffee tx = 258 bytes; contains everything needed to verify ownership and assign new owners.
#49-79 Propagation = flooding: any node seeing a valid unseen tx forwards to all peers; seconds to cover network.
#49-80 Bob can verify tx is well-formed, inputs unspent, fee sufficient -> accept with little risk pre-confirmation.
#49-81 Merchant may accept small-value txs with 0 confirmations: risk ~= credit-card no-signature payments.
#49-82 Mining serves 2 purposes: validate txs against consensus rules (security) + create new bitcoin (issuance schedule).
#49-83 Mining = competitive sudoku that resets each solution; asymmetric difficulty: hard to solve, easy to verify.
#49-84 PoW = repeatedly SHA256(block header + nonce) until hash matches pattern; quadrillions of hashes/sec network-wide.
#49-85 Evolution: CPU -> GPU -> ASIC; Jing's farm: thousands of ASICs, warehouse, mining pool participation.
#49-86 Mining pool = lottery pool: shared effort, proportional share of reward.
#49-87 Tx pool -> candidate block: highest-fee txs prioritized; miner includes coinbase paying own address (12.5 BTC + fees).
#49-88 Jing's pool found block #277316 in ~5 min; 420 txs including Alice's; 1 confirmation.
#49-89 Each subsequent block = another confirmation; exponentially harder to reverse as chain grows.
#49-90 6 confirmations convention = irrevocable; SPV verifies inclusion + depth rather than full validity.
#49-91 Bob aggregates many small payments into single larger payment; extends chain further.
#49-92 Ch3: Bitcoin Core = reference implementation (MIT, open source, 400+ contributors by 2016).
#49-93 Software completed BEFORE whitepaper: "make sure it worked before writing about it."
#49-94 Bitcoin Core includes wallet but is NOT for production wallets; use BIP-32/39 standards instead.
#49-95 Core architecture: wallet + tx/block validation engine + full network node.
#49-96 Build: git clone, ./autogen.sh, ./configure (--enable-wallet, --with-gui=no, --prefix), make (up to 1 hour), make install.
#49-97 Executables: bitcoind (daemon), bitcoin-cli (RPC helper), bitcoin-tx.
#49-98 Running a node = direct authoritative view; no third-party trust; contributes network robustness.
#49-99 Full-index node (2016): 2GB RAM, 125GB disk; initial sync days-weeks; VPS $25-50/month; Raspberry Pi possible.
#49-100 Why run a node: API access, validation per consensus rules, support network, no third-party reliance.
#49-101 First run demands rpcuser/rpcpassword in bitcoin.conf; recommend alertnotify for problems.
#49-102 Key config: datadir, prune (discard old blocks), txindex=1 (index ALL txs, needs -reindex later if added), maxconnections, maxmempool, minrelaytxfee, maxreceive/sendbuffer.
#49-103 txindex must be set at first run; retrofitting needs -reindex and full rebuild.
#49-104 bitcoind -printtoconsole for foreground debug; -daemon for background; startup scripts in contrib/init.
#49-105 bitcoin-cli getinfo: version, protocol, block height, connections, difficulty, relayfee, errors.
#49-106 JSON-RPC API over HTTP(S) port 8332; bitcoin-cli mirrors it; curl with --user + jsonrpc body.
#49-107 getrawtransaction + decoderawtransaction: retrieve by txid, decode vin/vout/scripts.
#49-108 Transaction malleability: txid not authoritative until confirmed; hashes modifiable pre-confirmation (fixed by segwit).
#49-109 Decoded tx: version, locktime, vin (txid, vout, scriptSig, sequence=4294967295), vout (value, scriptPubKey).
#49-110 scriptPubKey asm: OP_DUP OP_HASH160 <hash> OP_EQUALVERIFY OP_CHECKSIG = P2PKH.
#49-111 getblockhash(height) -> getblock(hash): full block JSON with merkleroot, tx list, time, mediantime, nonce, bits, difficulty, chainwork, prev/next hashes.
#49-112 Chain of exploration: follow inputs' txids backward through ownership history.
#49-113 python-bitcoinlib RawProxy: p.getinfo(), p.getrawtransaction(txid), p.decoderawtransaction(raw).
#49-114 Programmatic block-sum example: iterate 419 txs of block 277316, sum outputs = 10,322.07722534 BTC (incl 25 reward + 0.0909 fees).
#49-115 Block explorers may report totals EXCLUDING reward/fees — compare definitions, not just numbers.
#49-116 Libraries: C++ libbitcoin, JS bcoin/Bitcore/BitcoinJS, Java bitcoinj, Python pycoin/pybitcointools, Go btcd, Rust rust-bitcoin, C# NBitcoin, ObjC CoreBitcoin.
#49-117 Ch4: cryptography = proving knowledge/authenticity, not just encryption; bitcoin does NOT encrypt transactions.
#49-118 Ownership = digital keys + addresses + signatures; keys stored in wallets, independent of protocol.
#49-119 Signature = "witness" in cryptography terms; witness data testifies ownership.
#49-120 Key pair: private k (secret), public K = k*G; public = account number, private = PIN.
#49-121 Address = fingerprint of public key; abstraction like beneficiary name on a check; can also represent scripts.
#49-122 Public key crypto invented 1970s; one-way functions: prime exponentiation, EC multiplication.
#49-123 Signatures: different each time, same private key; verified against public key without revealing it.
#49-124 Public key can be computed FROM private key; storing only private key suffices.
#49-125 Private key = random number in [1, n-1], n = curve order ~1.158e77 (slightly < 2^256).
#49-126 Generation: 256-bit CSPRNG entropy -> SHA256 -> check < n-1; else retry. Coin+paper works too (toss 256 times).
#49-127 Private keyspace 2^256 ~ 10^77; visible universe ~10^80 atoms. Brute force infeasible.
#49-128 NEVER write your own RNG for keys: use CSPRNG with sufficient entropy; weak RNG = stolen funds (history proves it).
#49-129 Bitcoin Core: getnewaddress (shows public only), dumpprivkey (WIF); bx: seed | ec-new | ec-to-wif.
#49-130 K = k * G; G = generator point (fixed for all users); discrete log problem = infeasible reverse.
#49-131 Trapdoor function: easy forward (multiply), impossible reverse (divide); basis of unforgeable signatures.
#49-132 secp256k1: y^2 = x^3 + 7 over prime field Fp; p = 2^256 - 2^32 - 2^9 - 2^8 - 2^7 - 2^6 - 2^4 - 1.
#49-133 Curve over finite field = scattered dots, not smooth curve; math identical to real-number curve.
#49-134 Point at infinity = zero of EC addition; P + infinity = P; vertical tangent = infinity.
#49-135 EC addition geometry: line through P1,P2 intersects curve at third point; reflect in x-axis = P3.
#49-136 Same point addition = tangent line; calculus slopes work despite integer-only points.
#49-137 Addition associative: (A+B)+C = A+(B+C); multiplication = repeated addition kP.
#49-138 Example point on secp256k1 verified in Python: (x^3+7-y^2) mod p == 0.
#49-139 Public key K = (x,y) coordinates, 256 bits each; from example private key computed.
#49-140 OpenSSL EC_POINT_mul for EC math in most implementations.
#49-141 Address = RIPEMD160(SHA256(pubkey)) = 160-bit (20-byte); Base58Check-encoded, starts with "1".
#49-142 Address is NOT the public key; one-way hash derivation.
#49-143 Base58 = Base64 minus 0, O, l, I, +, / — avoids transcription ambiguity across fonts.
#49-144 Base58Check = version byte + data + 4-byte checksum = SHA256(SHA256(prefix+data))[:4].
#49-145 Checksum catches typos before funds are lost; wallet rejects invalid addresses.
#49-146 Version prefixes: address 0x00→"1", P2SH 0x05→"3", testnet 0x6F→"m/n", WIF 0x80→"5/K/L", BIP-38 0x0142→"6P", xpub 0x0488B21E→"xpub".
#49-147 libbitcoin C++ example: decode key -> ec_private -> ec_public -> short_hash -> 25-byte [version|hash|checksum] -> base58.
#49-148 Private key formats: raw 32B, hex 64 chars, WIF (5...), WIF-compressed (K/L... with 01 suffix).
#49-149 Same key, different encodings — all decode to the same number (bx wif-to-ec proves it).
#49-150 WIF-compressed = misnomer: the KEY is not compressed; the flag says "derive compressed public keys only".
#49-151 Compressed public keys: store only x (32B) + prefix 02/03 (y parity); y computed from curve equation; ~50% size saving.
#49-152 Prefix 02 = even y, 03 = odd y; uncompressed prefix = 04.
#49-153 Wallet choice of compressed vs uncompressed is signalled at export: K/L = compressed-only, 5 = uncompressed-only.
#49-154 pybitcointools example: random_key, decode_privkey, encode_privkey(wif), fast_multiply(G, k), pubkey_to_address.
#49-155 Python ECDSA library demo: full secp256k1 constants (_p, _r, _Gx, _Gy) defined inline; os.urandom for entropy.
#49-156 BIP-38 encrypted private keys: AES encryption with passphrase; prefix 6P; solves backup-vs-secrecy conflict.
#49-157 BIP-38 use case: paper wallets with memorized passphrase = offline + theft-resistant cold storage.
#49-158 P2SH addresses ("3"): hash of a SCRIPT instead of pubkey hash; BIP-16 (2012).
#49-159 script hash = RIPEMD160(SHA256(script)); version 0x05 -> "3" prefix.
#49-160 P2SH ≠ multisig necessarily: most common use is multisig, but any script possible.
#49-161 M-of-N multisig: 1-of-2 = joint account; 2-of-3 = corporate governance; threshold signatures.
#49-162 Vanity addresses: brute-force key generation until prefix matches; each extra char = 58x harder.
#49-163 Vanity difficulty table: 4 chars = 1 min on desktop; 8 chars = 13-18 years; 11 chars = 2.5M years.
#49-164 Vanity security double-edge: distinctive address deters substitution, but attackers can generate lookalikes matching first N chars cheaply.
#49-165 Defense: longer vanity prefix pushes attacker's cost 58^k higher; affordable to you may be unaffordable to attacker if reward small.
#49-166 Paper wallets: keys printed on paper; offline generation (boot pristine OS) = cold storage.
#49-167 Paper wallet risk: theft/photography; BIP-38 encryption mitigates; spend ALL at once (change-address leak risk).
#49-168 Withdraw paper wallet entirely in one spend: partial spends can leak key or strand change on compromised system.
#49-169 Ch5: wallet = UI + key data structure; "wallets contain keys, not coins."
#49-170 Coins = UTXOs on blockchain; control = sign with keys; balance = wallet-computed sum.
#49-171 Nondeterministic (JBOK) wallets: independent random keys; backup every new key or lose funds; discouraged.
#49-172 Deterministic wallets: all keys from single seed; seed re-derives everything; tree structure = HD.
#49-173 Industry standards: BIP-39 (mnemonic), BIP-32 (HD), BIP-43 (purpose), BIP-44 (multiaccount); interoperable wallet ecosystem.
#49-174 Mnemonic vs brainwallet: mnemonic = wallet-generated random words; brainwallet = human-chosen words (weak, humans bad at randomness).
#49-175 BIP-39: 128-256 bits entropy -> checksum (entropy/32 bits) -> 11-bit words from 2048-word dictionary -> 12-24 words.
#49-176 Entropy-to-words table: 128b→12 words, 160→15, 192→18, 224→21, 256→24.
#49-177 Mnemonic -> seed: PBKDF2(mnemonic, "mnemonic"+passphrase), HMAC-SHA512, 2048 rounds -> 512-bit seed.
#49-178 Key stretching (2048 rounds) makes brute-force passphrase guessing computationally expensive.
#49-179 Passphrase in BIP-39: every passphrase = different valid wallet; no "wrong" passphrase, only empty ones.
#49-180 Passphrase benefits: second factor + plausible deniability (duress wallet with small funds).
#49-181 Passphrase risks: death/incapacity = funds lost forever; backing it up with seed defeats the factor.
#49-182 Survivability: plan recovery for heirs; digital asset executor; else estate dies with key.
#49-183 iancoleman.github.io/bip39 = offline-usable generator for testing mnemonics/seeds/xprv.
#49-184 HD wallet: root seed -> HMAC-SHA512 -> master private key m + master chain code c; M = m*G.
#49-185 CKD function: HMAC-SHA512(parent key, chain code, index) -> 512 bits: left = child key, right = child chain code.
#49-186 Chain code introduces entropy: knowing child key + index ≠ siblings; need chain code too.
#49-187 Each parent: 2^31 normal children (other half reserved for hardened); infinite tree depth.
#49-188 Child keys indistinguishable from random keys; one-way derivation; no parent/sibling leakage (normal derivation).
#49-189 Extended key = key + chain code (512 bits); xprv/xpub Base58Check; sharing xpub = access to whole public branch.
#49-190 xpub-only deployments: web server generates unlimited receive addresses, holds NO private keys = theft-proof by design.
#49-191 Gabriel's web store: single address -> order-matching chaos at scale; xpub -> unique address per order, Trezor signs offline.
#49-192 Hardware wallets never export private keys; xpub export only; signing happens on-device.
#49-193 Risk of normal derivation: leaked child key + parent chain code -> ALL sibling keys AND parent key derivable.
#49-194 Hardened derivation: uses parent PRIVATE key in hash; breaks chain-code relationship; firewall in tree.
#49-195 Best practice: level-1 children always hardened (m/0', m/1'...); xpub branches only below hardened levels.
#49-196 Index ranges: 0..2^31-1 normal; 2^31..2^32-1 hardened (displayed with prime: i' = 2^31+i).
#49-197 HD paths: m/0 (first child), m/0/0 (grandchild), M/... for public; read right-to-left to root.
#49-198 BIP-43: first hardened child index = purpose namespace; one branch per purpose.
#49-199 BIP-44 structure: m/purpose'/coin_type'/account'/change/address_index; BTC=44'/0', testnet=44'/1', LTC=44'/2'.
#49-200 BIP-44 change level uses NORMAL derivation so xpubs can be exported safely for address generation.
#49-201 Example paths: M/44'/0'/0'/0/2 = 3rd receiving address of primary BTC account; m/44'/2'/0'/0/1 = 2nd LTC private key.
#49-202 Ch6: transactions = most important part; everything else exists to create/validate/record them.
#49-203 Block explorer views are CONSTRUCTED abstractions; raw tx has no addresses, no senders, no balances.
#49-204 Raw tx JSON: version, locktime, vin[] (txid, vout, scriptSig, sequence), vout[] (value, scriptPubKey).
#49-205 No coins/accounts/balances exist in the system; all are derived views for users.
#49-206 Outputs: amount in satoshis + locking script ("cryptographic puzzle"); recorded on ledger.
#49-207 UTXO set = all spendable outputs; every full node tracks it; transactions = state transitions of the UTXO set.
#49-208 Wallet balance = sum of UTXOs wallet's keys can unlock; scattered across hundreds of txs.
#49-209 Output serialization: 8B value (LE) + VarInt script size + script.
#49-210 Hex decode exercise: 0.015 BTC = 1,500,000 satoshis = 0x16E360, little-endian = 60 e3 16.
#49-211 Input = pointer (txid + vout index) + unlocking script + sequence number.
#49-212 Input value NOT stated in input; must retrieve referenced UTXO to know value or fee.
#49-213 Every validating node must also fetch referenced UTXOs — txs are incomplete without context.
#49-214 Fee calculation = multi-step: fetch prevout values, sum inputs, sum outputs, subtract.
#49-215 prevout-fetch function exists in every bitcoin library/API — universal operation.
#49-216 Input serialization: 32B txid (reversed byte order!) + 4B vout + VarInt script size + script + 4B sequence.
#49-217 Sequence 0xFFFFFFFF = disabled tx-replacement; final sequence state.
#49-218 Fees compensate miners AND deter DoS flooding; per-KILOBYTE not per-value.
#49-219 Fee = priority market: sufficient fee = next block; low fee = delayed/dropped; zero-fee era ended ~2016.
#49-220 minrelaytxfee default 0.00001 BTC/kB: below it = "free" tx, relayed only if mempool space.
#49-221 Services MUST implement dynamic fees: static fees cause "stuck" transactions and confused users.
#49-222 Fee estimation: average/median of last block to statistical models; high/medium/low priority tiers.
#49-223 bitcoinfees.21.co API: {fastestFee, halfHourFee, hourFee} in satoshi/byte; 80 sat/B recommended high at time.
#49-224 Median tx = 226 bytes → recommended fee 18,080 satoshis (0.00018080 BTC).
#49-225 Fees = Sum(Inputs) − Sum(Outputs); excess unclaimed = miner's tip; ALWAYS add change output.
#49-226 20-BTC input, 1-BTC payment, no change = 19-BTC fee. "Keep the change!" disaster.
#49-227 Eugenia's thousands of dust donations → 100+ input tx → larger than 1kB → higher fee; fee independent of VALUE, driven by SIZE.
#49-228 Script = Forth-like reverse-polish stack language; both locking and unlocking scripts in Script.
#49-229 Validation = execute unlocking script, then locking script with resulting stack; TRUE on top = valid.
#49-230 Script deliberately limited: no loops/Turing-completeness = bounded execution = no logic-bomb DoS.
#49-231 Stateless verification: all info in the script; same result everywhere; validity is universal and predictable.
#49-232 Locking script = scriptPubKey (spending condition); unlocking = scriptSig (satisfies condition).
#49-233 2010 security change: scripts executed SEPARATELY with stack transfer (was: concatenated; malformed scriptSig could corrupt).
#49-234 Stack = LIFO; push/pop; ops act on top; OP_ADD pops 2 pushes sum; OP_EQUAL pops 2 pushes TRUE/FALSE.
#49-235 Valid result: top = TRUE (0x01) or any nonzero or empty stack; invalid: FALSE ({}) or explicit halt (OP_RETURN/OP_VERIFY).
#49-236 Arithmetic example: 2 3 OP_ADD 5 OP_EQUAL → TRUE; even 3 OP_ADD 5 OP_EQUAL as a LOCKING script (anyone knowing 2 can spend).
#49-237 Stacked ops: 2 7 OP_ADD 3 OP_SUB 1 OP_ADD 7 OP_EQUAL → TRUE (2+7−3+1=7).
#49-238 P2PKH: OP_DUP OP_HASH160 <pubkeyhash> OP_EQUALVERIFY OP_CHECKSIG; unlocked by <sig> <pubkey>.
#49-239 Combined evaluation: sig+pubkey, DUP, HASH160, compare hash, CHECKSIG → TRUE iff signature valid for that key.
#49-240 ECDSA signatures: prove ownership (authorization), nonrepudiation, integrity (tx unmodifiable after signing).
#49-241 Each input signed INDEPENDENTLY; different owners can co-sign one tx (CoinJoin privacy uses this).
#49-242 Signature = (R, S); Fsig: ephemeral key pair from random k; R = x-coord of k*G.
#49-243 S = k^-1 (Hash(m) + dA*R) mod p; verify: P = S^-1 * Hash(m) * G + S^-1 * R * Qa; check P.x == R.
#49-244 CRITICAL: reusing k across two messages EXPOSES THE PRIVATE KEY — anyone can compute it.
#49-245 k-reuse incidents were real: improper RNG initialization; funds stolen.
#49-246 Fix: RFC 6979 deterministic k from transaction data + key; same k never repeats; industry standard.
#49-247 DER signature encoding: R and S in DER format, appended with SIGHASH byte (01 = ALL).
#49-248 SIGHASH flags: ALL (all ins+outs), NONE (all ins, no outs), SINGLE (input i, output i), +ANYONECANPAY (0x80 OR).
#49-249 SIGHASH mechanics: copy tx, truncate fields per flag, serialize, append sighash byte, hash, sign.
#49-250 SIGHASH commits the flag itself (can't be changed by miner) and always signs nLockTime.
#49-251 ALL|ANYONECANPAY = crowdfunding: single output, everyone adds+signs own input; valid only when total ≥ goal.
#49-252 NONE = bearer check: amount locked, recipient fillable by anyone.
#49-253 NONE|ANYONECANPAY = dust collector: tiny UTXOs donated for anyone to aggregate.
#49-254 Wallets only use SIGHASH_ALL in practice; exotic flags need custom software but enable novel contracts.
#49-255 Bitmask Sighash proposal (Elements): arbitrary miner-rewritable input/output bitmasks for complex precommitments.
#49-256 Block explorer "balance": decode address → pubkey hash → scan all outputs with matching P2PKH scripts → sum unspent.
#49-257 Maintaining UTXO-set view requires live network monitoring + consensus tracking; explorers go out of sync.
#49-258 ~80%+ of txs are P2PKH+SIGHASH_ALL so explorers handle them; "strange transactions" = different scripts, not errors.
#49-259 Ch7: script = technology of control; real applications build on script primitives.
#49-260 Two themes of Ch7: multisig + threshold, and script versions of timelocks.
#49-261 Multisig M-of-N: m-of-3 = corporate (2 signers); 3-of-3 = armored backup; 4-of-15 max standard.
#49-262 WARNING: 3-of-3 = all keys must exist or funds lost; 1-of-N = least secure (any single compromise).
#49-263 N-of-N multisig = joint control: every party signs or tx is invalid; no single party moves funds.
#49-264 CHECKMULTISIG has consensus-rule off-by-one bug: pops an EXTRA element off stack.
#49-265 Bug workaround: dummy 0x00 element pushed as extra item; can't be fixed (would fork consensus).
#49-266 Once a consensus bug is in the chain, it becomes PERMANENT: chains that "fix" it diverge.
#49-267 P2SH = hash of locking script in the output; full script revealed at spend time.
#49-268 P2SH benefit: complexity fee cost moved to SPENDER; sender sees only a hash (like paying to a lockbox).
#49-269 Compare: direct multisig = sender's script huge; P2SH = sender's script is one hash.
#49-270 P2SH security: funds safe as long as hash has no collision and script valid at spend.
#49-271 ChecksumTransaction = 2-of-3 multisig redeem script: ADD <pk1> ADD <pk2> ADD <pk3> CHECKMULTISIG (stack-based).
#49-272 P2SH script = HASH160 <scripthash> EQUAL; revealed redeem script must hash to it, then execute.
#49-273 P2SH supports arbitrary conditions, not just multisig (Mohammed's script example).
#49-274 P2SH + multisig together unlock complex contractual conditions with simple on-chain footprint.
#49-275 Data recording: output unlocking = scripts that always fail (unspendable) but carry data.
#49-276 Failed data outputs: UTXO pollution — nodes must track unspendable UTXOs forever.
#49-277 Digital Notary example: SHA256 of document in output → later prove document existed at that time.
#49-278 Permitted data carrier: OP_RETURN <data> with push-only data ≤80 bytes; provably unspendable.
#49-279 OP_RETURN outputs NOT in UTXO set → no bloat; fee cost only; doesn't break consensus.
#49-280 Timelocks enable future execution of a script; unlock: escrow, disputes, wills, DEX.
#49-281 nLockTime tx: "valid only after block N / time T"; before then, invalid; wallet-specific (some ignore).
#49-282 Locktime + sequence: sequence < 0xFFFFFFFF to enable locktime; 0xFFFFFFFF disables it.
#49-283 CheckLockTimeVerify (CLTV, BIP-65) = per-output timelock: pushes nLockTime onto stack, compares.
#49-284 CLTV changes from "time field" to "time expression language": conditions in scripts.
#49-285 CLTV use: final output locked for 3 months; locktime set; tx only valid when elapsed → can't broadcast early.
#49-286 Time delays: theft (delay between compromise and spend), backup of signing keys (recovery window), 2FA.
#49-287 BIP-68/BIP-112: relative timelocks via nSequence; CSV = CheckSequenceVerify.
#49-288 Absolute timelocks = not useful when tx is signed long before broadcasting; relative = from prevout confirmation.
#49-289 Relative timelock = smart-contract execution window: "X blocks after this input confirms".
#49-290 Relative timelocks critical for Lightning: revocation commitments with asymmetric timelocks.
#49-291 Lightning punishes cheating: publication of revoked commitment tx = steal ALL channel funds.
#49-292 Cheater has to wait (timelock), honest party can spend immediately (asymmetric) → enforcement without trust.
#49-293 Median-Time-Past (MTP): uses MEDIAN of last 11 block times, not last block time.
#49-294 MTP removes incentive for miners to lie about timestamps to satisfy time-based conditions.
#49-295 MTP = consensus-enforced; all nodes verify timelocks identically → deterministic contract validity.
#49-296 Fee sniping: re-mining recent blocks to steal fees; MTP + CLTV make it less profitable.
#49-297 Fee-sniping defense: wallets set locktime to current height; timelocked txs can't be included in re-mined old block.
#49-298 Conditional flow control: OP_IF/OP_ELSE/OP_ENDIF + OP_NOTIF; verbose vs concise IF-notation (iconic form).
#49-299 Flow control + timelocks = time-based contracts with multiple execution paths.
#49-300 Mohammed's 3-path company script: lawyer key + (2-of-3 partner signatures OR 90-day-later lawyer-only) → escalation/backup.
#49-301 3-path script structure: <lawyer_pk> OP_CHECKSIG OP_NOTIF <2-of-3 multisig> OP_ELSE <300000 CLTV> OP_DROP <lawyer_pk> OP_CHECKSIG OP_ENDIF.
#49-302 If-else code templates with TabIndent + highlight of IF-NOTIF-ELSE-ENDIF matching.
#49-303 Redundant terms in timelock scripts = ok (subtle); different opcodes serve different purposes.
#49-304 E2E on a real testnet script: datacarriersize 40 bytes → push data over 40 bytes for OP_RETURN.
#49-305 Ch8: P2P network = network layer; started with genesis block; protocol evolved over decades.
#49-306 Architecture: ad hoc decentralized, flat topology; nodes equal peers; no special server status.
#49-307 "Extended node" terms (mining pools, wallets, explorers, SPV) are generic-ish; nodes running proper protocol = core.
#49-308 All nodes: network discovery, sync/download blocks, validate txs/blocks, propagate + relay.
#49-309 Full nodes (mature): store full UTXO index; some store ALL txs (explorers) vs recent only.
#49-310 Mining nodes: solve PoW; merge-mined auxiliary chains.
#49-311 SPV/lightweight nodes: only block headers; request specific txs via merkle proofs.
#49-312 SPV = 1000x lighter than full chain; SPV vs full validation = block VALIDITY vs block EXISTENCE.
#49-313 SPV trusts most-worked chain (not strongest); "balance can be negative" if invalid block inserted.
#49-314 SPV security vs privacy tradeoff: bloom filters (BIP-37/111) vs full-node honest-heavy.
#49-315 Bloom filters = probabilistic structure: "Maybe Yes / Definitely No" membership test.
#49-316 Bloom filter params: N = # of elements; FPR "false positive rate" 1% → 10 bits per element.
#49-317 SPV node adds keys/hashes to filter → queries matching txs; filter hides exact addresses (privacy).
#49-318 Bloom filter = watchlist for transaction inclusion without revealing full addresses.
#49-319 SPV node updates filter as it discovers new addresses (change addresses) — filter is dynamic.
#49-320 BIP-37 FILTERLOAD/FILTERADD/FILTERCLEAR; BIP-111 NODE_BLOOM service bit; nodes may disable bloom for DoS prevention.
#49-321 Tor for privacy; BIP-150 P2P authentication; BIP-151 P2P encryption (bidirectional).
#49-322 Node discovery: no DNS/central — seeds with 9 hardcoded seed IPs in code (community-run).
#49-323 New node: seed IPs → peers → version/handshake → peers.txt; all seeds may be offline and network still works.
#49-324 Handshake: version message (protocol version, current block height); ack; peer exchange via addr.
#49-325 Heartbeats: ping/pong (nonces); disconnect if unresponsive.
#49-326 Initial block download: headers first (2,000 per message), then verify, then block data.
#49-327 Full-block sync: fetch 16 blocks per message (128 max), verify, repeat — pipeline.
#49-328 New-block propagation: inv (inventory) message → getdata → block download → validate → relay.
#49-329 Transaction propagation: tx → inv → getdata → tx payload; no data sent unless asked (inv).
#49-330 Relay networks (FIBRE, Falcon) = optimized block distribution for miners.
#49-331 Relay networks don't validate blocks = shortcuts; not part of consensus; security of consensus does NOT depend on them.
#49-332 IP-to-geolocation of bitcoin nodes ≠ node's identity; exit nodes, TOR, VPN, IPv6 all distort it.
#49-333 SPV node: connect to full node(s), sync headers, use bloom filters to find relevant txs.
#49-334 Network stack: bitcoin protocol runs on TCP port 8333 (mainnet), 18333 (testnet).
#49-335 Message structure: network magic + command (12 bytes) + payload size + checksum + payload.
#49-336 Message types: version, verack, addr, inv, getdata, getblocks, getheaders, tx, block, headers, mempool, ping, pong, reject, alert.
#49-337 Inv/getdata: track "seen" inventory (inv) vs "requested" data (getdata); different workflows.
#49-338 getblocks: "give me block hashes after this hash"; then getdata for each; old-style full-chain sync.
#49-339 getheaders: headers-only fast path for initial block download (like bitcoinj).
#49-340 Tx broadcast: wallet creates valid tx → send → inv/getdata by peers.
#49-341 Tx pool & orphan pool: local, transient, memory; UTXO set = global consensus state.
#49-342 Tx + mining nodes: miner constructs candidate block from its local tx pool.
#49-343 Mempool = per-node VIEW of network's expected next blocks; sizes vary (low/high traffic).
#49-344 Urgent tx fees: higher fee → miner priority; mempool-based fee estimators like smart fee.
#49-345 Orphan tx handling: if parent unknown, add to orphan pool, re-accept when parent arrives; garbage-collect orphans periodically.
#49-346 New block → remove txs in block from tx pool (they're now confirmed); orphan-elimination loop on mempool.
#49-347 Wallet-respawn: keys forgotten → scan blocks for addresses → rebuild UTXO index from blockchain.
#49-348 Ch9: blockchain = append-only, back-linked linked list of blocks; stored externally (LevelDB).
#49-349 Block = header (80 bytes) + txs; header hash identifies block; mined via PoW on header hash.
#49-350 Each block = linked to previous via prev_hash; genesis block = all ancestors → deterministic chain.
#49-351 No "position" in blockchain except height; multiple blocks can have same height (forks).
#49-352 Header fields: version (4B), prev_hash (32B), merkle_root (32B), timestamp (4B), difficulty target (4B), nonce (4B).
#49-353 80-byte header = tiny merkle-rooted summary of entire block's content.
#49-354 Block hash = SHA256(SHA256(header)), no nonce included; hash is block's ID.
#49-355 Block identifiers: hash (primary), height (secondary, ambiguous with forks).
#49-356 Genesis block: created by Satoshi; embedded in source; timestamp Jan 3, 2009.
#49-357 "The Times 03/Jan/2009 Chancellor on brink of second bailout for banks" = genesis message + timestamp proof.
#49-358 Genesis block's 50-BTC output unspendable (bug) — permanently non-spendable UTXO.
#49-359 Blocks chain back to genesis; every block's prev_hash = previous block's hash.
#49-360 Merkle tree = binary tree of hashes; leaves = tx hashes; pairwise-hashed up to root.
#49-361 Merkle tree efficiency: N txs → log2(N) hashes for proof; 4 txs = root from 2 hashes; huge blocks = tiny proofs.
#49-362 Transaction malleability: merkle proofs still work because txids are consistent (in segwit world).
#49-363 Duplicate txs in block edge case: Bitcoin Core handles two identical txs in a block (insane but consensus must hold).
#49-364 Block size validation: blocksize ≤ MAX_BLOCK_SIZE (1MB); block weight (segwit) = base + 3x witness ≤ 4M.
#49-365 Header chain = O(80 bytes) per block for SPV; full chain = O(block) per block.
#49-366 Testnet = parallel network, coins freely available, for development; resets rarely.
#49-367 Testnet ≠ devnet: real PoW, real consensus, just worthless coins.
#49-368 Testnet instability: low difficulty → wild swings, long block gaps; 20-minute rule resets difficulty.
#49-369 Segnet = segwit-only testnet (2015-2016); deprecated after segwit activated on testnet3.
#49-370 Regtest = local, private, controlled chain: instant blocks, full miner control, no peers needed.
#49-371 regtest ≠ testnet: regtest = single-user, instant; testnet = public, shared.
#49-372 Dev/test workflow: regtest for fast dev cycles → testnet for shared testing → mainnet for production.
#49-373 Using testnet: bitcoin.conf testnet=1; separate datadir; separate ports.
#49-374 getblockchaininfo on testnet: chain = "test", blocks/headers = height, difficulty, verificationprogress.
#49-375 Ch10: consensus = highest-level control; PoW mechanism of choice; forks & competition.
#49-376 Mining = decentralized: anyone anywhere can compete with a machine, no permission.
#49-377 Miners are paid in two ways: coinbase reward + fees; issuance AND security budget.
#49-378 10-minute cadence is DECORATIVE but significant: short = faster finality, more forks.
#49-379 Faster blocks → more forks, more orphans, more wasted work; slower = more secure but slower.
#49-380 Frequency tradeoff = security vs latency; 10 min was Satoshi's choice (any shorter = unstable).
#49-381 Satoshi's halving insight: inflation curve + finite supply is engineering choice, not law.
#49-382 Supply curve: 21M cap, halving every 210,000 blocks ≈ 4 years; ~99% mined by 2040.
#49-383 After issuance stops, miners paid ONLY in fees → the network must have real transaction value by then.
#49-384 Extrapolation: 21M cap from geometric series of halving rewards; sum = 2,100,000,000,000,000 satoshis.
#49-385 Reward changes = hard fork; rewards are defined in code; every node enforces; no ambiguity.
#49-386 Coinbase input: txid = all zeros, vout = 0xFFFFFFFF; 2-100 bytes of arbitrary data.
#49-387 Coinbase data = extra nonce + pool identity + extra data; can include messages.
#49-388 Coinbase maturity rule: coinbase outputs spendable only after 100 blocks (COINBASE_MATURITY).
#49-389 Coinbase maturity prevents chain reorgs from invalidating spends of just-mined coins.
#49-390 Jing's mining node: getblocktemplate RPC → assemble candidate → iterate nonce → submit.
#49-391 stratum protocol = mining pool communication; share difficulty for pool accounting.
#49-392 Coinbase reward = subsidy + fees; as subsidy declines, fees must rise for security.
#49-393 Pool with 42% hashpower (Jing) = still below 51%; decentralization metric = distribution of hashpower.
#49-394 Mining rewards: block reward split per pool accounting; PPS/PPLNS = fixed-per-share vs last-N-shares.
#49-395 Pooled mining: partial "shares" of lower difficulty; pool counts shares, distributes rewards.
#49-396 P2Pool = decentralized pool: shares = chain of mini-blocks; P2Pool worked but declined (smaller miners preferred simple pools).
#49-397 Block validation: structural (80B header), difficulty (PoW check), timestamp, coinbase maturity, tx validity.
#49-398 Difficulty = target's leading zeros; blocks must have hash < target; "bits" field = compact target representation.
#49-399 Bits format: 0x1b0404cb → exponent 0x1b, mantissa 0x0404cb; target = mantissa × 2^(8×(exponent−3)).
#49-400 Difficulty retarget: every 2016 blocks, compare actual vs expected time; adjust difficulty up/down.
#49-401 Retarget formula: new_target = old_target × (actual_2016_time / (2016 × 10 min)); bounded to 4x per cycle.
#49-402 Difficulty = 1 (genesis) to trillions (current); difficulty-1 = highest target = easiest.
#49-403 New node doesn't compute difficulty: it derives it from chain of 2016-block epochs; history is the authority.
#49-404 Consensus rules = validation; fork choice = "most-worked chain" not "longest chain" (chainwork).
#49-405 Forks: natural (two miners find block simultaneously) vs induced (rule changes).
#49-406 Natural forks self-resolve: next block extends one side; orphaned side discarded.
#49-407 Software-deployment forks: soft fork (tightening) vs hard fork (loosening); soft fork needs majority hashpower to stay on main chain.
#49-408 Hard fork example: block size increase — old nodes reject new blocks (chain splits).
#49-409 Soft fork flag day (uncoordinated) vs majority signaling (BIP-9 version bits).
#49-410 BIP-9: miners signal readiness in block version bits; activation when threshold % reached in window.
#49-411 BIP-9 states: DEFINED → STARTED → LOCKED_IN → ACTIVE (or FAILED); each soft fork gets its own bit.
#49-412 Soft forks historically: BIP-16 P2SH (controversial, activated by UASF threat), CLTV BIP-65, CSV BIP-68/112/113.
#49-413 Contentious soft fork lesson: miners can stall activation; users (full nodes) enforce with UASF.
#49-414 Consensus software development: conservative, risk-averse; bugs = permanent forks or theft.
#49-415 Ch11: security = different model; no passwords to steal; keys are the entire attack surface.
#49-416 Bitcoin's security model = different from banking: no recovery, no insurance, no centralized reversal.
#49-417 "Not your keys, not your coins" = self-custody = control AND responsibility.
#49-418 Root of trust: hardware wallet's secure element + screen (display what you sign) = final authority.
#49-419 Security vs convenience tradeoff: full cold storage = safest, least convenient; hot wallet = convenient, risky.
#49-420 Users must think about security BECAUSE of irreversibility; losses are permanent.
#49-421 Hardware wallets: trezor, ledger; private keys never leave device; screen verifies.
#49-422 Best practice layering: hot wallet (small, frequent) + cold storage (bulk) + multisig governance (institutional).
#49-423 Risk balancing: hot wallet = less than 5% of holdings; losses limited to hot exposure.
#49-424 Cold storage: offline signing, air-gapped systems, paper/metal backups, geographically distributed copies.
#49-425 Backup the SEED (mnemonic), not just keys; mnemonic = compact, human-transcribable, complete recovery.
#49-426 Risk diversification: multiple storage systems, multiple locations, multiple custodians; avoid single point of failure.
#49-427 Backup challenge: digital backups can be stolen as easily as keys; paper is durable but fragile.
#49-428 Paper durability: fire/water = destroyed; steel stamps (Billfodl etc.) survive disasters.
#49-429 Multisig for risk splitting: 2-of-3 where keys live in 3 different locations/systems = single theft insufficient.
#49-430 Multisig governance for institutions: 2-of-3 board, 3-of-5 execs; approvals become policy, not trust.
#49-431 Multisig = distributed trust: no single person can move funds; compromise of 1 key ≠ compromise of funds.
#49-432 Survivability: estate planning, dead-man switches, time-locked recovery paths for heirs.
#49-433 Ch12: blockchain tech stack = timestamp, hash, digital signature, PoW, P2P, blockchain ledger.
#49-434 15 building blocks = the "Lego" of decentralized systems; combinations = applications.
#49-435 Blockchain as trust machine: applications replace trust in institutions with trust in code.
#49-436 Colored coins: bitcoin outputs carry metadata representing assets (shares, deeds, coupons).
#49-437 Colored coins = "coins with meaning"; genesis output colors downstream outputs.
#49-438 Counterparty = protocol layer on bitcoin: assets, exchanges, feeds, betting on top of OP_RETURN.
#49-439 Counterparty = smart contract platform WITHOUT sidechain/fork: uses bitcoin's security.
#49-440 Payment channels = off-chain txs settled on-chain: two txs (fund, close), unlimited updates between.
#49-441 Channel = 2-of-2 multisig funding output; each commitment tx redistributes the 2-of-2.
#49-442 Channel updates = new commitment tx signed by both; old ones must be invalidated.
#49-443 Simple channel: no revocation = old commitment can be broadcast = cheating possible.
#49-444 Asymmetric revocable commitments: each party's version has THEIR output delayed (timelock) — the revocation path.
#49-445 Revocation key: broadcasting a revoked commitment gives the OTHER party everything after a delay.
#49-446 Hierarchy: revocation secret shared only when both agree to the NEXT state; consent = mutual progress.
#49-447 HTLC = conditional payment inside channel: hash preimage + timeout = atomic cross-channel routing.
#49-448 Routed payment: A→B→C via HTLCs; each hop = same hash H, decreasing timeouts → atomicity.
#49-449 Timeout asymmetry: closer to sender = LONGER timeout; failures refund in order; no funds trapped.
#49-450 Onion routing (Sphinx): each hop sees only next hop; privacy + path integrity combined.
#49-451 Lightning = network of channels: route payments across many channels; nodes earn fees.
#49-452 In Lightning, blockchain = arbitration layer only; disputes/closures go on-chain; everything else off-chain.
#49-453 Channel capacity = locked collateral; payments limited to capacity; rebalancing is an ongoing market problem.
#49-454 Appendix A (whitepaper): double-spending solved via timestamped chain + PoW voting = one-CPU-one-vote.
#49-455 Whitepaper: PoW difficulty adjusts to enforce 10-min cadence despite hashpower growth.
#49-456 Whitepaper: Poisson/Gambler's Ruin math: probability attacker catches up decays exponentially with confirmations.
#49-457 Whitepaper table: z=0→100%, z=1→~41%, z=6→~0.1% for q=0.1; confirmations buy certainty.
#49-458 Whitepaper: privacy = public keys are pseudonyms; a new keypair per transaction breaks linkability.
#49-459 Appendix B: full Script opcode tables: constants, flow control, stack, splice, bitwise, arithmetic, crypto.
#49-460 Opcode notes: OP_CHECKSIG/VERIFY are consensus-critical; OP_CAT etc. disabled for safety (historical vulns).
#49-461 Appendix C: BIP table: BIP-9, 11, 13, 16, 32, 37, 38, 39, 42, 43, 44, 60, 65, 68, 70, 111, 112, 113, 125, 130, 141-144, 147.
#49-462 Appendix D (segwit): separate witness data → breaks txid malleability → LN channels become safe.
#49-463 Segwit outputs: P2WPKH (OP_0 <20-byte>), P2WSH (OP_0 <32-byte>); version byte future-proofs.
#49-464 P2SH-embedded segwit: segwit outputs wrapped in P2SH for backward compatibility with old wallets.
#49-465 Segwit signatures commit VALUE of inputs too → hardware wallets can verify amounts (no blind signing of values).
#49-466 wtxid vs txid: witness tree hash vs tx tree hash; wtxid = 0 for coinbase; used for block validity.
#49-467 Segwit discount: witness data counted at 1/4 weight → economic incentive to use segwit + more capacity.
#49-468 BIP-143 = segwit signature hashing algorithm: fixes quadratic hashing, commits to values, deterministic.
#49-469 Net-new-UTXO rule: txs ADDING UTXOs pay more than txs consuming them → fights UTXO-set growth.
#49-470 Appendix E (Bitcore): full JS node + API + explorer; insight = UTXO-level queries in a web service.
#49-471 Appendix F (pycoin): ku (key utility: generate, convert, derive) + tx (transaction tooling).
#49-472 Appendix G (bx): libbitcoin command-line: seed, ec-new, ec-to-wif, ec-to-public, ec-to-address, sha256, base58 encode/decode, hd-new, hd-to-ec, message-sign.
#49-473 Colophon: typeset with LaTex; cover art by Antonopoulos; book community-funded via bitcoin tips.

## 10 TRADE2 TAKEAWAYS
#49-T1 UTXO state-transition doctrine (#49-48, #49-207): balance is a DERIVED VIEW, not stored state — system truth = set of unspent outputs. Trade2 lesson: never store derived aggregates as primary state; derive P&L/exposure from atomic position events, or drift and bugs follow.
#49-T2 Probabilistic finality (#49-5, #49-90, #49-457): 6 confirmations ≈ 0.1% reversal odds, never zero. Trade2 lesson: every "settled" backtest fill has a reversal probability; model fill confidence as decay-with-depth, not binary, especially for stop/exit fills.
#49-T3 Adaptive mechanism design — difficulty retarget (#49-7, #49-400, #49-401): adjust every 2016 blocks, bounded 4x per cycle, derived from history not recomputed. Trade2 lesson: parameter adaptation must be (a) periodic, (b) BOUNDED per cycle, (c) computed from recorded history — unbounded daily retunes = overfit instability.
#49-T4 Implicit fee = inputs − outputs (#49-76, #49-225, #49-226): forgetting the change output = accidental 19-BTC tip. Trade2 lesson: position sizing math must be complete — an unaccounted residual (slippage, unfilled remainder, fee drag) silently becomes a loss; always reconcile inputs−outputs to zero.
#49-T5 Fee market is SIZE-based, not VALUE-based (#49-218, #49-227): 100 dust inputs cost more than 1 whale input. Trade2 lesson: transaction cost scales with operation COUNT (rebuilt positions, fragmented orders), not notional; consolidating positions saves friction exactly like consolidating UTXOs.
#49-T6 Trust-minimization / root of trust (#49-98, #49-418, #49-431): verify at the authoritative layer (full node, secure element) instead of trusting middlemen. Trade2 lesson: signals must be verified at the data source (raw OHLCV revalidation) rather than trusting intermediate indicator state; single compromised input ≠ compromised system if validation is local.
#49-T7 Punish-cheating via asymmetric timelocks (#49-290, #49-291, #49-444, #49-445): cheater waits, honest actor acts immediately. Trade2 lesson: risk rules can be enforced asymmetrically — hard stop executes instantly, but re-entry after a stop-out carries a cooling-off lockout; the asymmetry itself is the deterrent against impulsive re-entry.
#49-T8 Consensus bugs are permanent (#49-264, #49-265, #49-266): CHECKMULTISIG off-by-one can never be fixed, only worked around. Trade2 lesson: once a rule is baked into validated baseline results, changing it invalidates all comparisons; document quirks, work around them, never silently "fix" mid-campaign (why engine is LOCKED).
#49-T9 Risk layering — hot < 5% (#49-419, #49-422, #49-423): hot wallet small, cold bulk, multisig governance. Trade2 lesson: capital layering — live micro-allocation (hot), validated baseline strategies (cold), experimental variants (testnet); losses in the experimental layer can never touch the baseline +5,731.07.
#49-T10 Turing incompleteness as safety (#49-40, #49-47, #49-230): no loops = bounded execution = no logic-bomb DoS. Trade2 lesson: keep strategy logic deliberately non-recursive and bounded — every rule must provably terminate; an indicator loop that can spin forever is a live-trading outage waiting to happen.
