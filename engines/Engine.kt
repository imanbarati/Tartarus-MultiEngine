package com.tartarus.multiengine

/**
 * Minimal engine contract. Host owns VpnService / TUN.
 * Each engine only starts/stops its own path and reports status.
 */
enum class EngineId {
    XRAY,
    UAC_POW,   // Aether + Psiphon
    UAC_DIRECT,
    TOR,
    FOXY,
    FREEGATE   // SoftEther (already in Tartarus-Portal)
}

data class EngineStatus(
    val running: Boolean,
    val message: String = "",
    val exitIp: String? = null
)

interface TunnelEngine {
    val id: EngineId
    fun start(configJson: String? = null): EngineStatus
    fun stop()
    fun status(): EngineStatus
}

/** Registry used by the connect screen / settings. */
object EngineRegistry {
    private val engines = linkedMapOf<EngineId, TunnelEngine>()

    fun register(engine: TunnelEngine) {
        engines[engine.id] = engine
    }

    fun get(id: EngineId): TunnelEngine? = engines[id]

    fun all(): List<TunnelEngine> = engines.values.toList()
}
