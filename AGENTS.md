# AGENTS.md — Project Rules, Architecture & Workflow

This file defines the persistent engineering standards, team workflow, and review process for **Wi-Fi FPV RC Car — Protocol RE & Security Framework** (Ex5). Every contributor and AI coding assistant must follow these rules in all sessions.

---

## 1. Project Context & Clean-Room Rule

- **Goal:** Perform a clean-room Reverse Engineering (RE) and Security Analysis of a consumer Wi-Fi FPV mini RC car from scratch, and build a modular, production-grade OOP Python framework around verified findings.
- **Target Hardware Profile:**
  - Broadcasts its own Wi-Fi Access Point (AP) with a single-client connection limit and a predictable password derived from the last 8 digits of its SSID.
  - Controlled via an undocumented proprietary wireless protocol over Wi-Fi (proportional throttle/steering, speed/steering ratios, headlights, taillights, ambient lighting, gyroscope self-stabilization).
  - Streams live 720p FPV video (H.265) from an onboard camera module.
- **Clean-Room Rule:** Never copy external control scripts. Every protocol byte, offset, checksum, and feature must be built strictly from our own verified RE findings (`docs/protocol_spec.md`).
- **Offline-First Testability:** Everything must be verifiable via `pytest` (unit tests + offline PCAP replay tests) without needing the physical car connected.
- **Ethics & Safety:** All RE and security tests are performed exclusively on course-provided lab hardware. Never test against third-party devices or networks.

---

## 2. Team Ownership & Git Workflow

### Team Ownership
- **Ilay (`git ilay`):** RE research, network/APK analysis, `TransportLayer`, `ProtocolCodec`, `SecurityModule`, `docs/protocol_spec.md`, `docs/security_report.md`.
- **Roie (`git roie`):** Repo setup, `docs/SRS.md`, `CarController`, `VideoStreamClient`, UI/dashboard, `pytest` unit & PCAP replay tests, demo preparation.

### Branching Strategy
- **NEVER commit directly to `main`.**
- **Integration branch:** `dev`
- **Ilay's feature branches:**
  - `feat/re-recon-docs`
  - `feat/transport-protocol`
  - `feat/security-module`
- **Roie's feature branches:**
  - `feat/repo-setup-srs`
  - `feat/car-controller`
  - `feat/video-ui`
  - `feat/tests-suite`

### Git Rules for AI Assistants
1. **NEVER** run `git commit`, `git push`, or change git author configs automatically.
2. After completing each logical unit of work (and ONLY after passing the Self-Audit Loop), STOP and output a **Git Checkpoint** block containing:
   - Exact branch to be on (including `git checkout -b ...` if it does not exist yet).
   - Which alias to run (`git ilay` or `git roie`) based on module/issue ownership.
   - Exact `git add` and `git commit -m "..."` commands using Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, `refactor:`) referencing the GitHub Issue (e.g., `Refs #6` or `Closes #6`).
   - Guidance on when to merge into `dev` or open a Pull Request.

---

## 3. Strict Engineering, OOP, Testing & Docs Standards

1. **Clean Code & Pure OOP:**
   - Python 3.10+, strict type hints everywhere, PEP 8 compliant.
   - Follow SOLID principles: small cohesive classes/methods, Single Responsibility, Abstract Base Classes (`ABC`) for interfaces, Dependency Injection (so hardware can be swapped with mocks/`PcapReplayTransport`), and `dataclass`/`Enum` for domain models.
   - Avoid god classes, duplicated logic, silent `except:` blocks, or messy hacks.
2. **ZERO Magic Numbers:**
   - Never hardcode unexplained numbers, byte offsets, headers, ports, timeouts, or min/max bounds inside logic.
   - Define every constant in dedicated constants/config modules or `Enum`s with descriptive names.
3. **Mandatory Full Code Documentation:**
   - Every module, class, method, and function MUST have a clear docstring structured with:
     - **Description:** Short, clear explanation of what it does and why.
     - **Args (Input):** Every parameter, its type, and meaning.
     - **Returns (Output):** Return type and meaning.
     - **Raises:** Any exceptions it intentionally raises (when applicable).
   - Add concise inline comments for non-obvious bit/byte operations, checksum math, or concurrency/heartbeat logic.
4. **Tests for Everything:**
   - For every new or modified module/class/function, write comprehensive `pytest` tests covering normal behavior, boundary/clamping cases, malformed inputs, and error handling.
   - Always run `pytest` after changes and verify every test passes with zero failures.
5. **Keep `docs/` and `README.md` Always Up-to-Date:**
   - After EVERY task, check if `README.md` (folder tree, usage instructions, architecture, milestone checkboxes) or any file in `docs/` (`SRS.md`, `protocol_spec.md`, `security_report.md`) needs to be updated — and update immediately so documentation never drifts from the actual code.

---

## 4. Mandatory "Tough Reviewer" Self-Audit Loop

Before responding or outputting a Git Checkpoint, audit the ENTIRE affected codebase against this checklist:

- [ ] **Works End-to-End:** Code runs cleanly without runtime errors, broken imports, or unhandled edge cases.
- [ ] **Clean OOP Design:** Properly modularized into clean classes/interfaces; no dead code, no duplicated logic, no circular imports.
- [ ] **Zero Magic Numbers:** Every offset, literal, port, limit, and flag is a named constant or `Enum`.
- [ ] **Complete Docstrings & Type Hints:** Every single function, method, and class has type hints and a docstring explaining purpose, inputs (`Args`), and outputs (`Returns`).
- [ ] **Tests Written & 100% Passing:** Full `pytest` coverage exists for the new/changed code, tests were actually executed, and all pass cleanly.
- [ ] **Docs & README Synced:** `README.md` and all relevant `docs/` files accurately reflect the current codebase and completed milestones.
- [ ] **Project & Branch Hygiene:** Follows clean-room RE rules, matches the assigned Issue, and touches only relevant files.

**STRICT LOOP RULE:** If ANY item fails, looks sloppy, or has even a minor bug or missing docstring/test — fix it immediately, re-run `pytest`, and re-verify the ENTIRE checklist from the top until every item passes 100%.
