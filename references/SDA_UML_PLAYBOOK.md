# SDA UML Playbook (v2.0) — Complete Craig Larman Modeling & Engineering Rules

> **Progressive Disclosure Guide:** Load ONLY the section needed for your current gate:
> - **Gate 0–1 (Discovery, FURPS+, Use Cases):** Sections 1–2
> - **Gate 2 (Conceptual Domain Model):** Section 3
> - **Gate 3 (Operation Contracts, SSD, Design SD, DCD, Java):** Sections 4–5
> - **Gate 4 (Package, Component, Deployment, Activity):** Section 6
> - **Gate 5–6 (Polymorphic UI, Real-Hardware Verification, Git):** Section 7

---

## 1. Unified Process (UP), Requirements Engineering, Scrum & FURPS+

- **4 UP Phases (Exact Scope Traps):**
  1. **Inception:** Vision, business case, scope, feasibility, **~10% core use cases** *(NEVER 100% requirements!)*.
  2. **Elaboration:** **Core executable architecture is iteratively coded & tested**, and **highest technical risks are resolved**.
  3. **Construction:** Remaining lower-risk features built iteratively.
  4. **Transition:** Beta testing, user training, production rollout.
- **Requirements Engineering (RE) vs. QA:** Standard RE = **Elicitation, Specification, Validation, Management** *(Verification is QA/testing, NOT RE)*.
- **Scrum Roles:** **Product Owner** maximizes product value & prioritizes backlog *(NOT Scrum Master — Scrum Master removes blockers and enforces process)*.
- **7-Step Idea-to-Execution Validation Gate:**
  1. Source & ground the idea (research gap or real-world problem).
  2. Validate dataset (for data/ML apps: professional-sourced data required; check model, accuracy, gap).
  3. Check prior art / existing solutions before building.
  4. Audit against common-failure traps (jargon mismatch, *"customer says cat, expects a lion"*, no UI visualization, weak research).
  5. Run 5-part requirement check (dataset, valid UC reference, organizational context, valid resources, contrast vs. alternatives).
  6. Break idea → small pieces → visual slides/prototype → execution.
  7. Derive Use Cases → Design → Test Plan *(Use Cases are **text**, not just ovals!)*.
- **FURPS+ Requirements Classification:**
  - **F**unctionality (features + **Security**!)
  - **U**sability · **R**eliability · **P**erformance *(must have measurable numbers: `< 2s`, `99.9% uptime`)* · **S**upportability
  - **`+` Constraints (`I-I-O-P-L`):** **I**mplementation (stack/language), **I**nterface (external APIs), **O**perations, **P**ackaging/Physical, **L**egal.

---

## 2. Use Case Diagrams & Level 5 Fully Dressed Use Cases

### A. System Boundary & Actor Ownership Test ("I Code It vs. Someone Else Codes It")
- **Primary Actor (Left):** Human role operating the software to achieve a goal (`Customer`, `Cashier`, `Admin`, `Librarian`).
- **Supporting / Secondary Actor (Right):** External system/API/hardware **owned/run by someone else** (`Stripe`, `JazzCash`, `Google Maps API`, `Firebase FCM`, `Barcode Scanner`, `Time` for scheduled jobs) OR service-fulfilling human roles (`Delivery Boy`, `Librarian`) assisting the Primary Actor.
- **Implicit Actors Rule:** Always ask *"To complete payment, tax, delivery, or alerts in the real world, what external service must help?"* — even if unstated in a short prompt.
- **NEVER Actors:** Internal code/modules (`CartManager`, `BillingEngine`, `AuthModule`), internal DB (`MySQL`/`SQLite`), UI screens/buttons, passive documents (`Receipt`, `Invoice`), proper names (`Ali` ❌ → `Student` ✅).

### B. 3 Valid Use Case Tests, Naming & CRUD Merge Rules
1. **Boss Test:** Delivers standalone business value (`Process Sale`, `Return Purchased Item` ✅; `Log In`, `Click Save` ❌).
2. **EBP Test (Elementary Business Process):** 1 person, 1 place, 1 time, adds measurable value, leaves data consistent.
3. **Size Test:** Sweet spot **3–9 steps** (reject 1-step micro-actions like `Enter Item ID` and multi-week processes like `Negotiate Contract`).
- **Naming:** Strict **Verb + Noun** (`Feedback` ❌ → `Submit Feedback` ✅). No standalone `Login` (put *"User is authenticated"* in Preconditions).
- **CRUD Merge Rule:** Merge into `Manage <Entity>` **ONLY** when **Same Actor + Same Entity + Routine CRUD** (`Add/Edit/Delete Book` → `Manage Books`). **NEVER merge** different actors (`Request Ride` vs `Accept Ride`), different workflows (`Checkout` vs `Return` vs `Renew`), or different entities.
- **Phantom Test (Business-Story Rule):** For offline business stories, name the box after the service, skip unaware secret targets (e.g., secret `Workshop`/`Branch Manager`), and model **ONLY** software-touching steps split by distinct EBP sittings.

### C. Diagram Relationships (Exact UML Notation)
- **`<<include>>` (Mandatory shared step):** Dashed arrow **Base `- - <<include>> - ->` Included**.
- **`<<extend>>` (Optional / "ONLY IF"):** Dashed arrow **Extension `- - <<extend>> - ->` Base** *(Base never knows about Extension)*.
- **Generalization (Actor or UC subtype):** **SOLID line + HOLLOW TRIANGLE (`───▷`)** pointing to Parent — **NEVER write `<<generalization>>` or `<<inherit>>` text!**

### D. Craig Larman Level 5 Fully Dressed Use Case Prose & BDD Rules
- **3 Immutable Prose Guardrails (3-Tier Audit Loop):**
  1. **Strict Black-Box (Zero Internal Machinery):** Never mention `DB`, `SQL`, `table`, `socket`, `thread`, `CPU`, `RAM`, `packet`, `regex`, `hash`, or UI buttons. *(Good: "System records the sale" · Bad: "writes to database" · Worse: "runs SQL INSERT")*.
  2. **Zero-Bracket Rule:** **NO parentheses `(` `)`** inside use case body prose — convert asides to clean clauses.
  3. **Zero-Failure-Word Rule:** **NEVER write `fail`, `failed`, or `failure`** — frame resilient observable conditions instead (*"Ping failed"* ❌ → *"Device does not respond to discovery messages"* ✅; *"Authorization failed"* ❌ → *"Owner identity format is invalid"* ✅).
- **11 Mandatory Sections:** Use Case Name, Scope, Level (`User-Goal`/`Subfunction`), Primary Actor, Stakeholders & Interests (**4-Bucket:** Primary Actor, Beneficiary, Business Owner, Regulator — software-only guarantees, NEVER `Database`), Preconditions, Success Guarantee (Postconditions), Main Success Scenario (2-column alternating `Actor Action` vs `System Response`), Extensions, Special Requirements (6 verifiable NFRs), Technology & Data Variations List (client UIs, OS, I/O devices).
- **Preconditions Formula:** (1) Authenticated, (2) Required account/catalog exists, (3) Hardware/link ready. **NEVER re-check a Precondition inside MSS Step 1!**
- **Postconditions Formula (Passive State Tense):** (1) Record saved & linked, (2) State/inventory/balance updated, (3) Proof/receipt generated.
- **6-Beat MSS Rhythm:** (1) Trigger → (2) Identify & Validate → (3) Core Input *(+ repeat line)* → (4) Confirm/Pay → (5) Final State Change → (6) Proof/Receipt. Only 3 step types allowed: Actor–System interaction, System validation, System state change.
- **Extensions & Cucumber BDD Alignment:** Number cleanly (`2a.`, `3a.`, `4a.`, `*a.`). Every extension path must map 1-to-1 to a verifiable Cucumber BDD test scenario.

---

## 3. Conceptual Domain Model & Real-World Modeling Subtleties

- **No-Computer Test:** Real-world conceptual classes (nouns) + primitive attributes + associations + multiplicities. **ZERO methods, ZERO UI/Controllers, ZERO SQL foreign keys.**
- **7 Discovery Questions:** Register/terminal? Actor role? Core transaction/product? Physical venue? Legal report/receipt? Payment mechanism? Description class?
- **Class vs. Attribute Test:** If a concept has independent identity or its own attributes (`Store`, `Room`, `Flight`), it is a **Class**, NOT an attribute.
- **Description Class Pattern:** Separate repeating catalog metadata (`ProductDescription`, `FlightDescription`, `MovieType`) from physical items (`Item`, `DVD`) so metadata survives at 0 stock.
- **Derived Attributes:** Prefix calculated values with `/` (`/total`, `/age`, `/wage`).

### Breaking Many-to-Many (`*..*`) — The 4-Step SQL Proof
- Direct `Customer (*) — (*) Item` violates **1NF** (multi-valued cells) or Primary Key uniqueness.
- Insert an associative middle class (`SalesLineItem`, `Enrollment`, `Visit`, `PrescriptionItem`) holding **1 left FK + 1 right FK** + relationship-specific attributes (`quantity`, `unitPrice`, `dosage`).
- **Golden Multiplicity Rule:** Because **1 middle row** links **1 left record** to **1 right record**, **BOTH OUTER ENDS ARE ALWAYS `1`:**
  `Customer (1) ── (0..*) Invoice (1) ◆── (1..*) LineItem (1..*) ── (1) Item`.

### 4 Mandatory Domain Model Subtleties & Traps
1. **Multi-Team Math & Dual-Role Associations (Kids' Hockey League):**
   - **Shared-Game Math:** `6` teams × `16` games each ÷ **`2` teams per game** = **`48` games** *(not 96!)*. Single round-robin across `n` teams = **`n * (n - 1) / 2`** games.
   - **Temporary Role ≠ Composition Subclass:** `Player`–`Team` is **Aggregation (`◇`)** (player survives team). Never make `Captain` a **Composition (`◆`)** subclass of `Team` (deleting the team would destroy the player!) — model `captain` as a **`1..1` (or `0..1`) named association role** to `Player`.
   - **Hierarchy Split:** Abstract `Game` → `RegularSeasonGame` + `PlayoffGame` (`round`, `winner`, `eliminatedTeam`).
2. **Historical State Split (EasyDVD Refactoring):**
   - Split `Loan` into **`CurrentLoan (0..3)`** (enforces active rental cap) and **`PastLoan (*)`** (preserves history).
   - Separate `MovieType` (Description Class: `rentalFee, lateFee, loanPeriod`) `1 ── *` `Movie` `1 ── *` physical `DVD` (`copy#`), linking `Loan` to `DVD`.
3. **Event Class vs. Fake "Statistics" (Car Parking):**
   - Never model a fake `Statistics` class! Model the underlying real-world **Event Class** (e.g., `Control` with `date, time`) from which statistics are derived.
4. **Aggregation (`◇`) vs. Composition (`◆`) — Lifecycle Survival Test & Java Code:**
   - **Composition (`A ◆──► B`):** Part dies with whole. In Java: `A` instantiates `new B(...)` internally (`lines.add(new Line(...))`).
   - **Aggregation (`A ◇──► B`):** Part survives whole. In Java: `B` is created outside and injected into `A`'s constructor/setter (`this.catalog = catalog;`).

---

## 4. Operation Contracts (Bridge Between SSD & Design SD)

Write an Operation Contract for complex system operations before drawing the White-Box Design SD:
- **Structure:** `Operation` (signature) · `Cross References` (Use Cases) · `Preconditions` · `Postconditions`.
- **Postconditions (Strictly Past-Tense State Changes — 3 Categories):**
  1. **Instance Creation:** *"An instance `sli` of `SalesLineItem` was created."*
  2. **Attribute Modification:** *"`sli.quantity` was set to `quantity`."*
  3. **Association Formed / Broken:** *"`sli` was associated with the current `Sale`."* / *"Association between `Member` and `CurrentLoan` was broken and moved to `PastLoan`."*

---

## 5. SSD, White-Box Design SD, Communication Diagrams, DCD & Right-to-Left Java

### A. Black-Box SSD vs. White-Box Design SD
- **SSD (Black-Box):** ONLY `:Actor` ↔ `:System`. Solid `lowerCamelCase(params)` arrows, dashed return arrows. **FORBIDDEN:** internal object creation, DB saves, UI clicks.
  - Frames: `loop [guard]`, `alt [cond] / [else]` (with dashed divider; nestable), `opt [cond]` (ONLY when NO else!), `break` (exit loop).
- **Design SD (White-Box) — 4-Question GRASP Method & 5 Message Types:**
  1. **Entry:** Actor → **Controller** (coordinates only — never bloated; Actor NEVER calls domain entities directly!).
  2. **Lookup?** → Catalog / **Information Expert** (`:ProductCatalog.getDescription(id)`).
  3. **Create (`new`)?** → **GRASP Creator** (`:Sale --<<create>>--> :SalesLineItem`) or **Factory** (**Pure Fabrication**).
  4. **Calculate / Vary / Save / Notify?** → **Information Expert** / **Polymorphism (Strategy)** / **Pure Fabrication** (`:PersistenceHandler.save()`, `:EmailService.send()`).
- **5 Arrow Types & Numbering Grammar:**
  1. **Synchronous Call (`──▶`):** Solid line, filled arrowhead; strict hierarchical numbering (`1:`, `1.1:`, `1.1.1:`, `1.2:`).
  2. **Return (`- - - >`):** Dashed line, open arrowhead; **NEVER gets a message number!**
  3. **Creation (`- - <<create>> - ->`):** Strikes box at **vertical creation height** (NOT top margin!). **NEVER `<<create>>` external systems** (`:Stripe`, `:SMSGateway`, `:FeePortal`) — they pre-exist at the top!
  4. **Self-Call (`↩`):** Solid loopback with nested activation bar.
  5. **Destruction (`X`):** Bold `X` terminates lifeline; no messages below.
- **Communication (Collaboration) Diagrams:** Network graph with plain link lines + decimal-numbered directional arrows (`1.1: makePayment()`).

### B. Deriving DCD from SD & The 6 UML Relationships
- Every incoming arrow `m(args)` on `:ClassB` → `+ public m(args)` in `ClassB`.
- Visibility: `+` `public`, `-` `private`, `#` `protected`, `~` package-private.
- **6 Relationships:**
  1. **Association (`──►`):** Permanent field (`private B b;` or `List<B>`).
  2. **Aggregation (`◇──►`):** Injected via constructor; part survives whole.
  3. **Composition (`◆──►`):** Created via `new` inside whole; part dies with whole.
  4. **Generalization (`──▷`):** Solid line + hollow triangle (`extends`).
  5. **Realization (`- -▷`):** Dashed line + hollow triangle (`implements`).
  6. **Dependency (`- -►`):** Temporary parameter or local variable (`void print(Printer p)`).

### C. Right-to-Left (`Leaf → Controller`) Java Coding & Syntax Guardrails
- **Right-to-Left Rule:** Code the rightmost **leaf classes** (zero outward arrows, e.g., `SalesLineItem`, `Payment`) **FIRST** → middle domain classes (`Sale`) → interfaces/strategies/DAOs → **Controller LAST** (every called constructor & method signature already exists!).
- **Java Syntax & Exam Traps:**
  - **Java ONLY** on SDA exams (`C++`/`C#` = 0 marks).
  - Exact inheritance syntax: `class C extends B implements A, D` *(never `extends class B`; interfaces `extends` other interfaces, never `implements`!)*.
  - **Checked Exceptions** (`IOException`, `SQLException`): compiler forces `try-catch`/`throws`. **Unchecked** (`RuntimeException` subclasses like `NullPointerException`): optional.
  - **Static classes:** Top-level class CANNOT be `static`; only nested inner classes can be `static`.

---

## 6. Package, Component, Deployment & Activity Diagrams

- **Package Diagram (6-Step Layered Rule):**
  - Empty folder = name in **center**; detailed folder (with `+`/`-` classes) = name in **top-left tab**.
  - Layer top-to-bottom: `Client UI --<<import>>--> Business Modules --<<access>>--> Repository / External APIs`. **Zero upward arrows, zero hardware names ("Server").**
  - **`<<import>>` vs. `<<access>>` Trap:** `<<import>>` is **public & transitive**; `<<access>>` is **private & non-transitive** (blocks UI from seeing DB/APIs transitively!). Neither exposes `private` (`-`) elements.
- **Component Diagram:**
  - **Black-Box:** `<<component>>` + Provided Lollipop (`──○`) + Required Socket (`──(`) + Ball-and-Socket assembly (`─o(─`).
  - **White-Box:** Internal classes; Provided = `- -▷`, Required = `- - <<use>> - ->`.
  - Physical `.jar`/`.war` = `<<artifact>>` linked via `--<<manifest>>-->`; config via `--<<use>>-->`. Swapping adapters behind an interface proves Low Coupling + Protected Variations.
- **Deployment Diagram (6-Step Rule):**
  - 3D `<<device>>` cubes, nested `<<execution environment>>` (OS, JVM, Tomcat, DB), `<<artifact>>` inside, **SOLID** physical links labeled with protocol/port (`HTTPS 443`, `JDBC 3306/5432`, `SMTP 587`, `Replication`, `USB/LAN`), multiplicities (`*`), and **Single Point of Failure (SPOF)** audit.
  - **Golden Trap:** NEVER draw a dashed artifact dependency across 2 nodes without a **solid physical link** connecting those 2 nodes!
- **Activity Diagram:**
  - Swimlanes = 1 column per role/department.
  - **Decision / Merge Diamond (`◇`)** = OR / `if-else` / loop entry.
  - **Fork / Join Thick Black Bar (`▬`)** = **CONCURRENT / AND parallel** flows (always paired!).
  - **Multiple end nodes (`◉`) ARE allowed** — cancelled/rejected branches go straight to their own `◉` (never merge/join back!).

---

## 7. Production UI Polymorphism, Real-Hardware Verification & Multi-Branch Git Discipline

### A. Polymorphic UI & Transition Contracts (NetShield Pattern)
- **HTML-First Prototype Gate:** Lock design tokens (colors, typography, radii, shadows) and verify proportions (`canvas.width = clientWidth` for 1:1 circles), animations, and **100% Black-Box UI copy** (zero `iw dev`, `iptables`, `SQL`, `SHA-256`, or fake hardcoded counts) in an interactive HTML prototype BEFORE writing JavaFX/React/Flutter code.
- **Polymorphic Screen/Transition Contract:** Define a `UseCaseScreen` / `TransitionSpec` interface so each screen declares its own **tagline, accent color, and outcome-neutral loader steps** (`> RESULT READY`, never hardcoding "Success"/"Failed" inside a loader!) — zero copy-pasted transitions across screens.
- **3-Tier Synchronized Motion:** Tier 1 Launch Splash → Tier 2 Forward/Back Page Curtain → Tier 3 Mid-Way Backend Action Loader.
- **Early Least-Privilege RBAC:** Separate `Student / Self-Service` vs. `Admin` behind role-based auth early; hide unauthorized controls completely rather than showing disabled buttons.

### B. Two-Tier Real-Hardware Verification & Benchmark Proof
1. **Tier 1 (Safe Local / No Root):** Subnet scan, TCP port check, gateway ping, hash-chain/DB verification, unit + controller edge-case tests (`mvn test` / runner observed passing after final edit).
2. **Tier 2 (Inline Gateway / Hardware Topology):**
   - Packet-forwarding rules (`iptables FORWARD`, traffic accounting, DNS/SNI blocking) only work when the host is literally the active gateway/hotspot (also check Docker `FORWARD` chain interactions).
   - **Never hardcode interface names or hotspot IPs** (`ap*`, `10.42.0.1`) — query OS hardware state generically (`iw dev`, default route, blank-input auto-detect).
3. **Chronological Visual Benchmark Proof (`benchmark.pdf`):** Pair desktop actions side-by-side with physical client-device proof photos in strict cause-and-effect order, render with brand tokens (`--print-to-pdf`), convert via `pdftoppm`, and visually inspect every page for zero overlap.

### C. Multi-Branch Team Git Discipline
- **Protect Teammate Code:** Never silently delete or overwrite a teammate's backend logic; when fixing a shared bug, **comment out** the original line with a clear explanation instead of deleting it.
- **Scoped Formatting:** Auto-format **ONLY** your assigned files — never pollute a teammate's diff.
- **Branch Hygiene:** Develop on an isolated branch (`temporary`), merge upstream `main` cleanly to verify zero conflicts, run the full test suite, and verify green before pushing.
