# Software Requirements Specification (SRS)
## Wi-Fi FPV RC Car — Protocol Reverse Engineering & Security Framework

- **Project:** Ex5 — Object-Oriented Programming & Cyber Reverse Engineering Final Project
- **Authors:** Ilay Or-Chen, Roie Benyaminov
- **Status:** Baseline v1.0 (Pre-RE Architecture Contract)
- **Related Documents:** [README.md](../README.md), [AGENTS.md](../AGENTS.md)

---

## 1. Purpose & Scope

This document defines the functional requirements, non-functional requirements, Object-Oriented Programming (OOP) architecture, and exact Python interface contracts for the **Wi-Fi FPV RC Car RE & Security Framework**.

The system replaces the proprietary mobile companion application of a consumer Wi-Fi FPV mini RC car with a clean-room, modular Python framework that:
1. Decodes and encodes the car's reverse-engineered wireless control protocol.
2. Controls the car safely with continuous heartbeat packets and failsafe stop behavior.
3. Receives and displays the live 720p H.265 FPV camera feed.
4. Analyzes live or recorded network traffic, executes controlled lab security Proof-of-Concepts (PoCs), and detects protocol anomalies.
5. Supports **offline-first verification** via `pytest` and sanitized `.pcap` replay without requiring the physical car connected.

> **Clean-Room & Ethics Constraint:** Every protocol byte, offset, and checksum implemented in this framework must originate strictly from our own verified RE findings (`docs/protocol_spec.md`). All live tests are restricted exclusively to course-provided lab hardware.

---

## 2. Functional Requirements (FR)

### 2.1 Protocol Reverse Engineering & Codec
- **FR-01 (Protocol Documentation):** The project shall document verified Wi-Fi AP details, gateway IP, open TCP/UDP ports, packet framing, byte offsets, checksum logic, and video stream format in `docs/protocol_spec.md`.
- **FR-02 (Command Encoding):** `ProtocolCodec` shall serialize typed domain command objects (`DriveCommand`, `LightCommand`, `ConfigCommand`) into raw byte frames with valid headers and checksums.
- **FR-03 (Packet Decoding):** `ProtocolCodec` shall parse raw byte frames back into structured command/telemetry objects and raise explicit `ProtocolDecodeError` exceptions on malformed headers, invalid lengths, or bad checksums.

### 2.2 Vehicle Control & Safety
- **FR-04 (Proportional Control):** `CarController` shall accept normalized proportional throttle (`-1.0` to `1.0`) and steering (`-1.0` to `1.0`) inputs, clamping out-of-range values safely.
- **FR-05 (Auxiliary Controls):** `CarController` shall support toggling headlights, taillights, ambient lighting, speed/steering ratios, and gyroscope self-stabilization.
- **FR-06 (Background Heartbeat):** `CarController` shall maintain a background keep-alive/control loop transmitting the current vehicle state at the protocol-required interval.
- **FR-07 (Failsafe Emergency Stop):** `CarController` shall provide an `emergency_stop()` method and context-manager cleanup that immediately sends a neutral stop-and-center command before closing the transport.

### 2.3 FPV Video Streaming
- **FR-08 (Live Video Ingestion):** `VideoStreamClient` shall connect to the car's FPV stream endpoint, decode frames with low-latency buffering (dropping stale frames rather than queuing lag), and expose the latest frame to the UI or logger.

### 2.4 Security Analysis & Controlled Lab PoCs
- **FR-09 (Real-Time Packet Analysis):** `PacketAnalyzer` shall inspect raw packets, decode them via `ProtocolCodec`, and produce structured inspection records (timestamp, source/destination, command summary, checksum validity).
- **FR-10 (Controlled Lab PoCs):** `SecurityModule` shall provide isolated, lab-only PoC routines for:
  - Predictable Wi-Fi password derivation from the car's SSID.
  - Single-client AP/session lockout analysis.
  - Unencrypted command replay and injection testing.
- **FR-11 (Anomaly Detection):** `AnomalyDetector` shall evaluate packet streams and flag anomalies such as unexpected packet rates, invalid checksum bursts, or unauthorized source IP addresses.

### 2.5 Offline Testing & UI
- **FR-12 (Offline PCAP Replay):** `PcapReplayTransport` shall implement the `TransportLayer` interface to replay sanitized `.pcap` captures from `captures/`, enabling full decoding and anomaly-detection tests without hardware.
- **FR-13 (User Interface):** The `src/ui/` package shall provide a CLI (and optional live GUI dashboard) for manual driving, live packet inspection, and FPV video viewing.

---

## 3. Non-Functional Requirements (NFR)

- **NFR-01 (Pure OOP & SOLID):** Strict separation of concerns using Abstract Base Classes (`ABC`), Dependency Injection, `dataclass`/`Enum` domain models, and zero circular imports.
- **NFR-02 (Zero Magic Numbers):** All byte offsets, header constants, ports, timeouts, and clamping bounds must be defined as named constants or `Enum` members.
- **NFR-03 (Type Safety & Documentation):** Python 3.10+ with strict type hints everywhere and full docstrings (`Description`, `Args`, `Returns`, `Raises`) on every module, class, method, and function.
- **NFR-04 (Testability):** 100% of core logic (codec, controller state/clamping, replay transport, anomaly detector) must be verifiable offline via `pytest` with zero hardware dependency.
- **NFR-05 (Low-Latency Responsiveness):** Control heartbeat jitter and video frame buffering must remain low enough for interactive real-time driving during the live class demonstration.
- **NFR-06 (Safety & Ethics):** No testing against third-party networks or devices; all raw APKs and unsanitized captures remain excluded from version control via `.gitignore`.

---

## 4. High-Level OOP Architecture

### 4.1 Component Interaction Diagram

```text
+-----------------------+       +-------------------------+       +-----------------------+
|    UI / CLI / Demo    | <---> |      CarController      |       |   VideoStreamClient   |
+-----------------------+       | (State, Heartbeat, Stop)|       | (Low-Latency FPV Feed)|
            ^                   +------------+------------+       +-----------------------+
            |                                |
            v                                v
+-----------------------+       +-------------------------+
|    SecurityModule     | <---> |      ProtocolCodec      |
| (Analyzer / PoCs / AD)|       |   (Encoder / Decoder)   |
+-----------+-----------+       +------------+------------+
            |                                |
            +---------------+----------------+
                            v
              +---------------------------+
              |    TransportLayer (ABC)   |
              +-------------+-------------+
                            |
          +-----------------+-----------------+
          v                                   v
+-------------------+               +--------------------+
| LiveUdpTransport  |               | PcapReplayTransport|
| (Real Wi-Fi Car)  |               | (Offline Testing)  |
+-------------------+               +--------------------+
```

### 4.2 UML Class Diagram

```mermaid
classDiagram
    class TransportLayer {
        <<abstract>>
        +connect() None
        +send(payload: bytes) int
        +receive(timeout: float) bytes | None
        +close() None
        +is_connected() bool
    }

    class LiveUdpTransport {
        -host: str
        -port: int
        +connect() None
        +send(payload: bytes) int
        +receive(timeout: float) bytes | None
        +close() None
        +is_connected() bool
    }

    class PcapReplayTransport {
        -pcap_path: Path
        +connect() None
        +send(payload: bytes) int
        +receive(timeout: float) bytes | None
        +close() None
        +is_connected() bool
    }

    class ProtocolCodec {
        +encode_drive(cmd: DriveCommand) bytes
        +encode_light(cmd: LightCommand) bytes
        +encode_config(cmd: ConfigCommand) bytes
        +decode(raw_packet: bytes) DecodedPacket
        +compute_checksum(payload: bytes) int
        +verify_checksum(raw_packet: bytes) bool
    }

    class CarController {
        -transport: TransportLayer
        -codec: ProtocolCodec
        +start() None
        +stop() None
        +set_drive(throttle: float, steering: float) None
        +set_lights(cmd: LightCommand) None
        +apply_config(cmd: ConfigCommand) None
        +emergency_stop() None
    }

    class VideoStreamClient {
        -stream_url: str
        +connect() None
        +read_frame() Any | None
        +disconnect() None
        +is_running() bool
    }

    class SecurityModule {
        -transport: TransportLayer
        -codec: ProtocolCodec
        +derive_default_password(ssid: str) str
        +analyze_packet(raw_packet: bytes, source_ip: str) PacketReport
        +replay_packet(raw_packet: bytes, count: int, interval_s: float) int
        +detect_anomalies(reports: list~PacketReport~) list~AnomalyAlert~
    }

    TransportLayer <|-- LiveUdpTransport
    TransportLayer <|-- PcapReplayTransport
    CarController --> TransportLayer : injects
    CarController --> ProtocolCodec : injects
    SecurityModule --> TransportLayer : injects
    SecurityModule --> ProtocolCodec : injects
```

---

## 5. Python Interface Contracts

All future modules in `src/` must adhere to the following interface contracts so components developed in parallel by Ilay and Roie integrate without friction.

### 5.1 `TransportLayer` (`src/transport/base.py`)

```python
from abc import ABC, abstractmethod


class TransportLayer(ABC):
    """Abstract interface for live network sockets and offline PCAP replay."""

    @abstractmethod
    def connect(self) -> None:
        """Open the underlying socket or load the PCAP capture."""

    @abstractmethod
    def send(self, payload: bytes) -> int:
        """Transmit raw bytes to the target and return the byte count sent."""

    @abstractmethod
    def receive(self, timeout: float = 0.5) -> bytes | None:
        """Receive the next packet payload, or return None on timeout/EOF."""

    @abstractmethod
    def close(self) -> None:
        """Release all network or file resources safely."""

    @property
    @abstractmethod
    def is_connected(self) -> bool:
        """Return True if the transport is currently open and ready."""
```

### 5.2 `ProtocolCodec` (`src/protocol/codec.py`)

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class DriveCommand:
    """Normalized proportional driving command (-1.0 to 1.0)."""
    throttle: float = 0.0
    steering: float = 0.0


@dataclass(frozen=True)
class LightCommand:
    """Vehicle lighting state command."""
    headlights: bool = False
    taillights: bool = False
    ambient_mode: int = 0


@dataclass(frozen=True)
class ConfigCommand:
    """Vehicle ratio and stabilization settings."""
    speed_ratio: float = 1.0
    steering_ratio: float = 1.0
    gyro_enabled: bool = True


class ProtocolCodec:
    """Encodes domain commands to raw protocol frames and decodes raw bytes."""

    def encode_drive(self, command: DriveCommand) -> bytes: ...
    def encode_light(self, command: LightCommand) -> bytes: ...
    def encode_config(self, command: ConfigCommand) -> bytes: ...
    def decode(self, raw_packet: bytes) -> object: ...
    def compute_checksum(self, payload: bytes) -> int: ...
    def verify_checksum(self, raw_packet: bytes) -> bool: ...
```

### 5.3 `CarController` (`src/controller/car_controller.py`)

```python
class CarController:
    """Manages vehicle state, background heartbeat loop, clamping, and failsafe stop."""

    def __init__(
        self,
        transport: TransportLayer,
        codec: ProtocolCodec,
        heartbeat_interval_s: float = 0.05,
    ) -> None: ...

    def start(self) -> None: ...
    def stop(self) -> None: ...
    def set_drive(self, throttle: float, steering: float) -> None: ...
    def set_lights(self, command: LightCommand) -> None: ...
    def apply_config(self, command: ConfigCommand) -> None: ...
    def emergency_stop(self) -> None: ...
```

### 5.4 `VideoStreamClient` (`src/video/stream_client.py`)

```python
from typing import Any


class VideoStreamClient:
    """Connects to the FPV camera stream with low-latency latest-frame buffering."""

    def __init__(self, stream_url: str, reconnect_delay_s: float = 1.0) -> None: ...
    def connect(self) -> None: ...
    def read_frame(self) -> Any | None: ...
    def disconnect(self) -> None: ...

    @property
    def is_running(self) -> bool: ...
```

### 5.5 `SecurityModule` (`src/security/security_module.py`)

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class PacketReport:
    """Structured inspection record for a single captured packet."""
    timestamp: float
    source_ip: str
    raw_length: int
    checksum_valid: bool
    summary: str


@dataclass(frozen=True)
class AnomalyAlert:
    """Security anomaly alert emitted by the AnomalyDetector."""
    severity: str
    rule_name: str
    description: str
    timestamp: float


class SecurityModule:
    """Facade coordinating PacketAnalyzer, controlled lab PoCs, and AnomalyDetector."""

    def __init__(self, transport: TransportLayer, codec: ProtocolCodec) -> None: ...
    def derive_default_password(self, ssid: str) -> str: ...
    def analyze_packet(self, raw_packet: bytes, source_ip: str) -> PacketReport: ...
    def replay_packet(self, raw_packet: bytes, count: int = 1, interval_s: float = 0.05) -> int: ...
    def detect_anomalies(self, reports: list[PacketReport]) -> list[AnomalyAlert]: ...
```

---

## 6. Verification & Traceability Matrix

| Requirement | Verification Method | Target Module / Artifact |
| :--- | :--- | :--- |
| FR-01 | Manual review against Wireshark/JADX logs | `docs/protocol_spec.md` |
| FR-02, FR-03 | `pytest -m unit` (encoding, decoding, checksum, malformed bytes) | `src/protocol/`, `tests/` |
| FR-04 – FR-07 | `pytest -m unit` (mock transport) + live hardware validation | `src/controller/`, `tests/` |
| FR-08 | Live hardware stream test + mock frame reader unit test | `src/video/`, `tests/` |
| FR-09 – FR-11 | `pytest -m pcap` + controlled lab PoC logs | `src/security/`, `docs/security_report.md` |
| FR-12 | `pytest -m pcap` using sanitized `captures/*.pcap` | `src/transport/`, `tests/` |
| FR-13 | Live in-class demo & backup video recording | `src/ui/` |
