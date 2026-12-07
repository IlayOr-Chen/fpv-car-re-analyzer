# Wi-Fi FPV RC Car — Protocol RE & Security Framework

## Team Members
- **Ilay Or-Chen**
- **Roie Benyaminov**

---

## 1. Overview & Goal
Low-cost Wi-Fi FPV RC cars use undocumented network protocols to communicate with their official mobile apps for driving controls, lighting, settings, and live video. Because security is usually an afterthought on this type of hardware, these devices often have predictable credentials, unencrypted traffic, and no command authentication.

In this project, we perform a **from-scratch Reverse Engineering (RE) and security analysis** of a Wi-Fi FPV RC car. Instead of relying on existing scripts, we independently capture, analyze, and document the car's communication protocol—and build a clean, Object-Oriented Python framework to control the car, inspect live traffic, and demonstrate security weaknesses in a safe lab setup.

---

## 2. Project Specification (Spec)

### Core Deliverables (MVP)
1. **Network & Service Discovery:** Identify the car's Wi-Fi AP setup, gateway IP, open TCP/UDP ports, and active control/video services.
2. **Protocol Reverse Engineering:** Analyze both live traffic (Wireshark / PCAP) and the companion Android app (APK) to document:
   - Connection setup and heartbeat (keep-alive) behavior.
   - Proportional throttle and steering byte layout.
   - Extra controls (headlights, taillights, ambient lights, throttle/steering ratios, camera actions).
   - Packet framing, checksum calculation, and live FPV video stream format.
3. **Modular OOP Framework:** Build a well-structured Python application that replaces the mobile app, supports keyboard/programmatic control, decodes packets in real time, and logs traffic clearly.
4. **Security Assessment (Controlled Lab PoCs):** Document real weaknesses found during testing (e.g., predictable Wi-Fi password derived from SSID, single-client lockout, unencrypted/unauthenticated UDP commands, replayable packets) and demonstrate controlled Proof-of-Concept tests alongside basic anomaly detection.

### Stretch Goals
- Live GUI/dashboard showing the FPV camera feed next to real-time decoded packets and manual controls.
- Basic packet fuzzer to test how the car handles malformed bytes or invalid checksums.
- Simple anomaly detector that flags unexpected packet rates, bad checksums, or unauthorized sources.

---

## 3. OOP Architecture

The codebase is split into decoupled components behind clear interfaces, so protocol logic, network I/O, security tools, and tests can be developed independently (including offline testing with recorded PCAPs without needing the physical car connected).

```text
+-----------------------+       +-------------------------+
|    UI / CLI / Demo    | <---> |      CarController      |
+-----------------------+       | (State & Heartbeat Loop)|
                                +-----------+-------------+
                                            |
                                            v
+-----------------------+       +-------------------------+
|    SecurityModule     | <---> |      ProtocolCodec      |
| (Sniffer/Replay/Audit)|       |   (Encoder / Decoder)   |
+-----------+-----------+       +-----------+-------------+
            |                               |
            +---------------+---------------+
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

### Main Components
- **`TransportLayer` (Abstract Base Class):** Common interface (`connect`, `send`, `receive`, `close`) implemented by live network sockets for the real car and a PCAP replay driver for offline testing.
- **`ProtocolCodec`:** Converts domain command objects (`DriveCommand`, `LightCommand`, `ConfigCommand`) into raw byte packets (including headers and checksums), and parses raw bytes back into structured objects.
- **`CarController`:** Manages current driving state, background heartbeat loop, input bounds (clamping), and safe stop-and-center shutdown.
- **`VideoStreamClient`:** Connects to the car's live FPV camera stream with low-latency buffering and exposes frames to the UI/logger.
- **`PacketAnalyzer` & `SecurityModule`:** Sniffs and decodes traffic, executes controlled security tests (replay, injection, session contention), and reports anomalies.

---

## 4. Reverse Engineering Workflow
1. **Recon:** Inspect Wi-Fi AP details, gateway IP, and open ports (`ipconfig`, `arp`, `nmap`).
2. **Static Analysis:** Decompile the companion app (`APK`) with `JADX` to locate socket code, command builders, checksum logic, and undocumented controls.
3. **Dynamic Traffic Capture:** Record clean, isolated `.pcap` sessions (idle, forward, reverse, steering, lights) and verify packet structure in Wireshark.
4. **Hardware Validation:** Test decoded packets step-by-step on the physical car (safely lifted off the floor) before integrating into the OOP framework.

---

## 5. Tech Stack & Testing Strategy
- **Language:** Python 3.10+
- **RE & Networking:** Wireshark, `nmap`, `JADX`, `Scapy` / Python `socket`
- **Video & Display:** OpenCV (`opencv-python`) / FFmpeg
- **Testing (`pytest`):**
  - **Unit Tests:** Validate `ProtocolCodec` encoding/decoding, checksum logic, and clamping edge cases.
  - **Offline PCAP Tests:** Replay recorded `.pcap` captures through `PcapReplayTransport` to test parsing and anomaly detection without hardware.
  - **Live Hardware Tests:** Verify real-time responsiveness, heartbeat stability, and failsafe emergency stop on the car.

---

## 6. Project Milestones

### Milestone 1 — Setup, Recon & Protocol Discovery
- [ ] Set up GitHub repository, folder structure, and SRS document (`docs/SRS.md`).
- [ ] Perform Wi-Fi / IP / port scan on the car and record baseline network behavior.
- [ ] Analyze companion APK and capture isolated PCAP traffic.
- [ ] Publish initial byte-level protocol specification (`docs/protocol_spec.md`).

### Milestone 2 — Core OOP Control Framework (MVP)
- [ ] Implement `TransportLayer`, `ProtocolCodec`, and `CarController`.
- [ ] Add `pytest` unit tests for packet encoding, decoding, and checksum validation.
- [ ] Verify live driving and auxiliary controls (lights/modes) on the physical car from Python.

### Milestone 3 — FPV Video & Security Analysis
- [ ] Integrate `VideoStreamClient` for live camera feed viewing.
- [ ] Implement `PacketAnalyzer` and controlled security PoCs (credential predictability, lockout, replay/injection).
- [ ] Add offline PCAP replay tests and basic anomaly detection.
- [ ] Document findings and recommended mitigations (`docs/security_report.md`).

### Milestone 4 — Polish & Final Demo
- [ ] Finalize documentation, class diagrams, and clean CLI/dashboard interface.
- [ ] Record backup demo videos (live control, packet decoding, and security PoC).
- [ ] Prepare and deliver the live in-class demonstration.

---

## 7. Planned Repository Structure

```text
fpv-car-re-analyzer/
├── AGENTS.md                   # Persistent project rules, workflow & audit standards
├── README.md
├── LICENSE
├── .gitignore
├── pyproject.toml              # Project metadata & pytest configuration
├── requirements.txt
├── docs/
│   ├── SRS.md                  # Software Requirements Specification
│   ├── protocol_spec.md        # Reverse-engineered byte-level protocol docs
│   └── security_report.md      # Security findings & mitigations
├── captures/                   # Sanitized PCAP files for offline testing
├── src/
│   ├── transport/              # TransportLayer ABC + Live / Replay drivers
│   ├── protocol/               # Command models & ProtocolCodec
│   ├── controller/             # CarController & heartbeat loop
│   ├── video/                  # FPV stream client
│   ├── security/               # Sniffer, Replay PoC & Anomaly Detector
│   └── ui/                     # CLI / Live Dashboard
└── tests/                      # pytest unit & PCAP replay tests
```

---

## 8. Ethical & Safety Notice
All reverse engineering and security tests in this project are performed exclusively on lab hardware provided for this university course. No testing is conducted against third-party devices or networks.
