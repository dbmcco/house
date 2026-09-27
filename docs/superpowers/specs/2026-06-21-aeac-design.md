# Design Spec: Adaptive Enphase Autonomous Controller (AEAC)

**Date:** 2026-06-21  
**Status:** Approved  
**Scope:** Enphase Ecosystem (Solar, Battery, EVSE)

## 1. Mission & North Star
To provide an autonomous, energy-aware management layer for the Enphase ecosystem that optimizes for a hybrid of **Cost Minimization** and **Battery Resilience**, while utilizing an **Adaptive Learning System** to ensure hardware stability and prevent power-state oscillation ("bouncing").

## 2. Functional Boundaries
*   **In-Scope**: Enphase IQ Gateway telemetry (Solar, Battery SoC proxy via CTs, Grid Price) and configuration management (Mode switching, `min_soc`/`max_soc` adjustments).
*   **Out-of-Scope**: External IoT devices (Nest, etc.), long-term historical analytics, or cloud-based predictive ML modeling (for V1).

## 3. Architecture: The 6-Layered Guarded Cycle

The system operates on a **Guarded Decision Cycle**, moving from raw telemetry to stabilized, verified hardware configuration.

### Layer 1: Event Listener & Sanitization
*   **Function**: Ingests telemetry from the IQ Gateway (Solar production, Battery SoC proxy via CT readings, Grid Price).
*   **Safety Guards**: 
    *   **Monotonicity Checks**: Rejects out-of-order or regressive timestamped events.
    *   **Freshness/TTL Validation**: Discards data that has exceeded the allowed age (preventing decisions on stale "ghost" values).

### Layer 2: Operational State Store (Local Snapshot)
*   **Function**: Maintains a module-local, high-fidelity snapshot of the environment.
*   **Purpose**: Ensures all rules are evaluated against a coherent, unified state rather than fragmented, asynchronous event streams.

### Layer 3: Signal Conditioning (The Foundation of Stability)
*   **Function**: Prevents sensor noise and rapid electrical oscillations from triggering hardware changes.
*   **Mechanisms**:
    *   **Hysteresis Bands**: Defines "Entry" and "Exit" thresholds (e.g., Start discharge at $0.38/kWh; Stop at $0.32/kWh).
    *   **Minimum Dwell Time**: Enforces a mandatory duration for any state change to prevent rapid toggling.

### Layer 4: Rule Evaluation Engine
*   **Function**: Executes prioritized, weighted business logic against the State Snapshot.
*   **Priority Hierarchy**:
    1.  `Hardware Safety (Critical)`
    2.  `Battery Reserve/Health (Essential)`
    3.  `User Overrides (Manual)`
    4.  `Economic Optimization (Optimal)`

### Layer 5: Adaptive Meta-Controller (The Learning System)
*   **Function**: Monitors the stability of the controller itself and self-adjusts to prevent "bouncing."
*   **Mechanism**:
    *   **Stability Monitoring**: Tracks the frequency of state transitions.
    *   **Auto-Tuning**: If transition frequency exceeds a defined threshold, this layer automatically **widens the Hysteresis Bands** or **increases the Minimum Dwell Time** in Layer 3.

### Layer 6: Command & Configuration Dispatcher
*   **Function**: Translates high-level "Intents" into actionable Gateway configurations.
*   **Implementation**: Issues idempotent configuration updates (e.g., `min_soc`, `max_soc`, power modes) with `command_id` and `reason` for auditability/traceability.

## 4. Failure Modes & Safety
*   **The "Preserve Reserve" Protocol**: If any critical sensor source becomes stale or unparseable (TTL expiry), the controller immediately enters a **Fail-Safe state**, halting all active discharging and reverting to a "Safety-First" configuration to protect battery longevity and grid stability.

## 5. Success Metrics
*   **Economic**: Reduction in total seasonal energy expenditure vs. baseline.
*   **Technical**: Zero instances of hardware power-state "flapping" (oscillations) detected by the Meta-Controller.
*   **Reliability**: Successful maintenance of minimum battery SoC during peak pricing periods.
