# WASM Runtime Investigation (for Tartarus-MultiEngine)

**Date:** 2026-12-12  
**Context:** Evaluating WebAssembly runtimes as a possible way to share engine logic between Android and Windows, isolate components, or ship portable protocol modules.

---

## 1. Executive summary

| Goal | Recommendation |
|------|----------------|
| **Best overall standards / security** | **Wasmtime** (Bytecode Alliance) |
| **Best “run anywhere” + multi-language embed** | **Wasmer** |
| **Best for Android / small footprint** | **WAMR** (Intel) or Wasmer |
| **Best pure-Go embedding** | **wazero** |
| **Edge / AI / cloud-native** | **WasmEdge** |

**For this project right now:**
- WASM is **useful for shared pure logic** (config validation, routing rules, SNI helpers, protocol state machines, crypto utilities).
- WASM is **not yet a good replacement** for the high-performance data path of Xray, Aether, Psiphon, or full TUN handling on mobile.
- The most realistic near-term use is **portable modules** that both the Android and Windows clients can load, plus optional experimental engines.

There is prior art for circumvention tools (WATER paper — WebAssembly Transport Modules) and experimental Xray-in-WASM (config playgrounds). Full production tunnels still rely on native cores.

---

## 2. Major runtimes (late 2026)

### Wasmtime (Bytecode Alliance)
- **Stars / status:** ~19k, industry standard
- **Language:** Rust
- **License:** Apache-2.0
- **Strengths:** WASI Preview 2, Component Model reference implementation, Cranelift, strong security story, excellent embedding API
- **Weaknesses:** Slightly heavier than pure embedded options
- **Android:** Embeddable via native library
- **Best for:** Secure, standards-compliant modules; desktop + future Component Model composition

### Wasmer
- **Stars / status:** ~21k (most starred)
- **Language:** Rust
- **License:** MIT
- **Strengths:** Multiple backends (Singlepass / Cranelift / LLVM), WASIX, very good multi-language SDKs, Android support confirmed in backend matrix
- **Weaknesses:** Component Model support still catching up in places
- **Android:** Supported (Cranelift / LLVM / Singlepass backends)
- **Best for:** “Write once, run on Android + Windows + more” with flexible performance vs compile-time trade-offs

### WasmEdge
- **Stars / status:** ~11k
- **Language:** C++
- **License:** Apache-2.0
- **Strengths:** Strong edge/AI plugins, good networking benchmarks in some tests, Kubernetes-friendly
- **Best for:** Edge deployments or if AI features are later added

### WAMR (WebAssembly Micro Runtime – Intel)
- **Stars / status:** ~6k
- **Language:** C
- **License:** Apache-2.0
- **Strengths:** Extremely small footprint, AOT + JIT, designed for IoT/embedded, explicit Android support, SGX option
- **Best for:** Mobile binary size and memory pressure; embedding inside an Android VpnService process

### wazero
- **Stars / status:** ~6.5k
- **Language:** Pure Go (zero CGO)
- **License:** Apache-2.0
- **Strengths:** Dead-simple embedding in Go programs, no native dependencies
- **Best for:** Windows side if it stays Go/Python-hybrid, or any Go tooling around the project

### Others worth knowing
- **Wasm3** — ultra-fast interpreter, great cold start, lower peak throughput
- **Wasmi** — interpreter, popular in blockchain
- **GraalWasm / Chicory** — JVM world

---

## 3. Networking capabilities (critical for us)

### Current state (WASI 0.2)
- `wasi-sockets` exists (TCP, UDP, name lookup) and is **capability-based** (deny-by-default — host must grant network access).
- This is good for security but means the host (Android VpnService or Windows process) must carefully expose sockets or a TUN bridge.
- Full high-performance packet processing / TUN device ownership is still awkward in pure WASM; the host usually owns the real TUN and feeds bytes to/from the module.

### Browser / pure-web limitations
- No raw TCP/UDP from the browser sandbox without relays (WebSocket bridges, etc.).
- Projects like `wasmnet` exist specifically to proxy WASI sockets over WebSocket.

### Relevant research
- **WATER** (WebAssembly Transport Executables Runtime) — academic work on distributing circumvention transports as WASM modules so the main app does not need constant full updates. Highly relevant conceptually.
- Experimental **Xray-js** style projects compile parts of Xray-core to WASM mainly for config validation / playgrounds, not full high-pps tunnels.

**Conclusion for Tartarus:** Treat WASM modules as **guests** that speak a clean host interface (read/write byte streams, config in, stats out). Keep the real TUN / VpnService / WinTUN ownership in native code.

---

## 4. Fit for Tartarus-MultiEngine

### Good use cases
1. **Shared config & routing logic** between Android and Windows (parse once, behave the same).
2. **Protocol helpers / SNI / fingerprint logic** that change often and benefit from fast updates without full app releases.
3. **Experimental engines** (e.g. parts of Foxy’s HTTP/2 or ClientHello splitting) where performance is secondary to portability and isolation.
4. **Plugin system** — users or advanced builds can drop extra `.wasm` modules.

### Poor use cases (for now)
- Replacing Xray-core or Aether data plane on Android (latency, battery, pps).
- Full SoftEther / FreeGate replacement.
- Anything that needs tight integration with Android VpnService lifecycle or Windows system proxy without a native bridge.

### Suggested architecture if we adopt WASM
```
Native host (Android VpnService / Windows service)
  ├── owns TUN / system proxy
  ├── loads Wasmtime or Wasmer / WAMR instance
  ├── grants limited wasi-sockets or custom host functions
  └── talks to WASM module via:
        - config JSON / bytes in
        - bidirectional stream or packet interface
        - stats / log callbacks
```

Prefer **one** primary runtime per platform to avoid shipping multiple large engines:
- Android → **WAMR** (size) or **Wasmer** (features)
- Windows → **Wasmtime** or **Wasmer**

---

## 5. Practical next steps (if we pursue this)

1. Spike: compile a tiny Rust “echo + simple TLS ClientHello mutator” to WASM and embed it with WAMR on Android + Wasmtime/Wasmer on Windows.
2. Measure: binary size impact, cold start, and throughput on a mid-range phone.
3. Decide whether any existing UAC / Patterniha / Foxy pure-logic pieces are worth extracting into `.wasm`.
4. Document the host↔guest ABI so future engines can target it.
5. Keep this optional — native engines remain the default path.

---

## 6. Quick reference links

- Wasmtime: https://github.com/bytecodealliance/wasmtime
- Wasmer: https://github.com/wasmerio/wasmer
- WasmEdge: https://github.com/WasmEdge/WasmEdge
- WAMR: https://github.com/bytecodealliance/wasm-micro-runtime
- wazero: https://github.com/tetratelabs/wazero
- wasi-sockets: https://github.com/WebAssembly/wasi-sockets
- WATER paper (circumvention transports): search “Just add WATER: WebAssembly-based Circumvention Transports”
- Comparison hub (2026): https://wasmruntime.com/

---

## 7. Recommendation for the task list

Add a low-priority item under Phase 6 (or a new “Research” section):

- [ ] Optional: evaluate WAMR vs Wasmer for a small shared WASM module (config validation or SNI helper) that both Android and Windows can load.

Do **not** block any Phase 0–5 work on WASM. Native ports of UAC PoW / Direct / etc. remain higher priority.
