# GRASP, Larman Quality, SOLID & All 11 GoF Patterns (v2.0)

> **Progressive Disclosure Guide:** Load this reference during **Gate 3 (Design SD & DCD)** and **Gate 6 (Code & Architecture Reviews)**.
> - **Quality & Runtime Pipeline:** Section 1
> - **All 9 GRASP Patterns, Contraindications & Anti-Pattern Cures:** Section 2
> - **SOLID Mapping:** Section 3
> - **All 11 GoF Patterns (Picker + Java Structural Signatures + Crucial Distinctions):** Sections 4–5

---

## 1. Larman's "Good Designer & Better Quality Software"
According to Craig Larman (*Applying UML and Patterns*), skillful **Responsibility Assignment** (**Knowing** = data/associations vs. **Doing** = actions/creating/coordinating) is the #1 skill in OO design:
1. **Localized Change (Low Ripple Effect):** Adding a new vendor/rule means adding 1 new class, not editing 10 existing classes.
2. **High Cohesion:** Every class has one focused job readable in 60 seconds.
3. **Low Coupling:** Modules communicate via stable interfaces, not concrete implementations.
4. **The 2 Golden GoF Principles:**
   - **Program to an Interface, NOT an Implementation** (`Payment p = new CardPayment();`).
   - **Favor Object Composition over Class Inheritance** (runtime swapping, zero fragile parent-child coupling, zero combinatorial subclass explosion).
5. **Unified GRASP Runtime Pipeline (The LEGO Flow):**
   `UI Layer` → `Controller (Pure Fabrication)` → `Domain Information Experts (State & Math)` → `Creator (Whole-Part Instantiation)` → `Pure Fabrications (DB/OS/Email/Crypto)` — continuously evaluated by `Low Coupling` & `High Cohesion`. *(In Graphify/PageRank audits, Façade Controllers act as primary hubs and Audit/Persistence Repositories act as completion sinks.)*

---

## 2. All 9 GRASP Patterns + Contraindications & Override Rules

| # | Pattern | Core Rule | Classic Example | Contraindication / Override Rule |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **Information Expert** | Assign responsibility to the class that ALREADY holds the required data. | `Sale.getTotal()` sums `SalesLineItem.getSubtotal()`. | **OVERRIDDEN by Pure Fabrication** when data-owner doing technical work (SQL, sockets, email) destroys High Cohesion & Low Coupling (*The Larman Crossroads*). |
| 2 | **Creator** | Let `B` create `A` if `B` contains/aggregates, records, closely uses, or holds init data for `A`. | `Sale` creates `SalesLineItem`; `Register` creates `Sale`. | **OVERRIDDEN by Factory (Pure Fabrication)** when creation requires complex `if/switch` logic, config lookup, subclass selection, or object pooling/recycling. |
| 3 | **Controller** | First non-UI object receiving a system event (`Façade Controller` for small apps; `Use-Case/Session Controller` for complex apps). | `Register`, `OrderController`, `NetworkScanController`. | **Cure for Bloated Controller:** Split Façade into Use-Case Controllers; delegate math to **Information Experts** and I/O to **Pure Fabrications**. Bad candidates: human actors, UI widgets, passive records, OS drivers. |
| 4 | **Low Coupling** | Minimize concrete dependencies between classes; pass IDs or interfaces rather than whole object graphs. | Depend on `IPaymentService`, not `JazzCashAPI`. | Do not over-decouple stable core JDK/standard types (`String`, `List`). |
| 5 | **High Cohesion** | Keep each class's responsibilities tightly focused on one purpose. | Separate UI, Business Service, and DAO. | Avoid extreme micro-fragmentation that explodes indirection without clarity. |
| 6 | **Polymorphism** | Replace type-checking `if/else` or `switch` chains with polymorphic interface operations. | `payment.pay()` overridden by `Cash` & `Card`. | Avoid speculative polymorphism when behavior never varies by type. |
| 7 | **Pure Fabrication** | Invent a clean technical class (not in Domain Model) to preserve Cohesion & Low Coupling. | `PersistenceHandler` (DAO), `EmailService`, `Factory`, `Sha256Hasher`. | Subdivide large Pure Fabrications (`PersistentStorage` → `ConnectionPool` + `QueryBuilder` + `EntityMapper`). Do not overuse so much that domain objects become anemic data bags. |
| 8 | **Indirection** | Insert a mediator object between two elements to avoid direct coupling. | `Adapter`, `Controller`, `Facade`, `AuditLedgerBridge`. | Skip unnecessary pass-through wrappers where direct domain association is already stable. |
| 9 | **Protected Variations** | Identify predicted points of instability/change and wrap them behind a stable interface. | `ITaxCalculator`, `IPaymentGateway`, `PacketCaptureDriver`. | **Principle vs. Blueprint:** PV is the high-level GRASP principle; **Strategy, Adapter, Factory, and Observer** are concrete GoF blueprints implementing PV. Don't wrap things that never vary (avoid speculative over-engineering). |

### Anti-Pattern Flaw Diagnosis & Cures (Exam & Code Review Checklist)
1. **Skipped Association Trap:** `A` calls `C` directly, bypassing container `B` → **Fix:** Route through `B` (`Bank → Ledger → Account`).
2. **Bloated Controller Trap:** Controller computes totals or executes SQL → **Fix:** Move math to Domain Expert (`Sale.getTotal()`), move SQL to Pure Fabrication DAO.
3. **Domain-Doing-SQL Trap:** Entity (`Sale`, `Patient`) imports `java.sql.*` or calls `DriverManager` → **Fix:** Extract `PersistenceHandler` / `Repository` interface (Pure Fabrication + Protected Variations).
4. **Type-Switch Cascade Trap:** `if (type.equals("CARD")) ... else if (type.equals("JAZZCASH"))` → **Fix:** Replace with **Polymorphism / Strategy** + **Factory**.

---

## 3. SOLID Alignment
- **SRP (Single Responsibility):** 1 reason to change (= **High Cohesion**).
- **OCP (Open/Closed):** Open for extension, closed for modification (= **Polymorphism + Protected Variations**).
- **LSP (Liskov Substitution):** Subtypes must be safely substitutable for base types without breaking contracts.
- **ISP (Interface Segregation):** Prefer small, role-focused interfaces over fat god-interfaces.
- **DIP (Dependency Inversion):** High-level and low-level modules both depend on abstractions (= **Program to an Interface**).

---

## 4. The 10-Second GoF Pattern Picker & Exact Java Structural Signatures (All 11)

### Creational Patterns (3)

1. **Singleton** — *Trigger:* "Strictly ONE shared global instance" (Config, Logger, DB Pool).
   ```java
   public class AppConfig {
       private static AppConfig instance;
       private AppConfig() {}
       public static synchronized AppConfig getInstance() {
           if (instance == null) instance = new AppConfig();
           return instance;
       }
   }
   ```
2. **Simple Factory / Factory Method** — *Trigger:* "Hide conditional `new` creation (`if type == A`)" or "Let subclasses decide which product to instantiate".
   ```java
   // Simple Factory (Pure Fabrication)          // Factory Method (Subclass Hook)
   public class PaymentFactory {                 public abstract class Dialog {
       public static IPayment create(String t) {     protected abstract Button createButton();
           if ("CARD".equals(t)) return new Card();  public void render() { createButton().draw(); }
           return new Cash();                    }
       }
   }
   ```
3. **Abstract Factory** — *Trigger:* "Create matching FAMILIES of related objects (`WinButton + WinCheckbox` vs. `MacButton + MacCheckbox`)".
   ```java
   public interface UIFactory {
       Button createButton();
       Checkbox createCheckbox();
   }
   public class MacFactory implements UIFactory { /* returns MacButton + MacCheckbox */ }
   ```

### Behavioral Patterns (4)

4. **Strategy** — *Trigger:* "Swappable algorithms/rules chosen at runtime" (Payment, Tax, Shipping, Isolation).
   ```java
   public interface IPaymentStrategy { void pay(double amount); }
   public class Checkout {
       private IPaymentStrategy strategy;
       public void setStrategy(IPaymentStrategy s) { this.strategy = s; }
       public void execute(double amt) { strategy.pay(amt); }
   }
   ```
5. **Observer** — *Trigger:* "1-to-many live auto-notifications when state changes" (Stocks, Alerts, Promos).
   ```java
   public interface Observer { void update(String event); }
   public interface Subject {
       void attach(Observer o);
       void detach(Observer o);
       void notifyObservers();
   }
   // ConcreteSubject holds private List<Observer> observers = new ArrayList<>();
   ```
6. **State** — *Trigger:* "Object automatically transitions its own lifecycle states (`Pending → Paid → Shipped`, `Idle → HasCoin → Dispensing`)".
   ```java
   public interface OrderState { void next(Order ctx); }
   public class Order {
       private OrderState state = new PendingState();
       public void setState(OrderState s) { this.state = s; }
       public void proceed() { state.next(this); } // PendingState calls ctx.setState(new PaidState())
   }
   ```
7. **Template Method** — *Trigger:* "Fixed algorithm skeleton with customizable subclass steps".
   ```java
   public abstract class DataExporter {
       public final void export() { fetch(); format(); save(); } // final locks skeleton!
       protected abstract void format();
       protected void fetch() { /* shared */ }
       protected void save()  { /* shared */ }
   }
   ```

### Structural Patterns (4)

8. **Adapter** — *Trigger:* "Connect incompatible 3rd-party / legacy API to our expected interface without editing either".
   ```java
   public interface IPaymentGateway { void charge(double pkr); } // Our Target
   public class StripeAdapter implements IPaymentGateway {
       private final LegacyStripeSDK adaptee; // Composition wraps incompatible API
       public StripeAdapter(LegacyStripeSDK sdk) { this.adaptee = sdk; }
       public void charge(double pkr) { adaptee.makeCentsCharge((int)(pkr * 100)); }
   }
   ```
9. **Facade** — *Trigger:* "One simple unified entry method hiding a complex multi-class subsystem".
   ```java
   public class HomeTheaterFacade {
       private final Amplifier amp; private final Projector proj; private final Lights lights;
       public void watchMovie(String title) { lights.dim(); proj.on(); amp.setVolume(8); }
   }
   ```
10. **Composite** — *Trigger:* "Recursive tree / part-whole hierarchy (`File` & `Folder`, `Employee` & `Department`)".
    ```java
    public interface FileNode { int getSize(); }
    public class FileLeaf implements FileNode { public int getSize() { return bytes; } }
    public class FolderComposite implements FileNode {
        private final List<FileNode> children = new ArrayList<>();
        public int getSize() { return children.stream().mapToInt(FileNode::getSize).sum(); }
    }
    ```
11. **Decorator** — *Trigger:* "Dynamically stack optional add-ons/power-ups at runtime without subclass explosion (`new Milk(new Sugar(new Coffee()))`)".
    ```java
    public interface Beverage { double cost(); }
    public abstract class BeverageDecorator implements Beverage {
        protected final Beverage wrapped;
        protected BeverageDecorator(Beverage b) { this.wrapped = b; }
    }
    public class MilkDecorator extends BeverageDecorator {
        public MilkDecorator(Beverage b) { super(b); }
        public double cost() { return wrapped.cost() + 50.0; }
    }
    ```

---

## 5. High-Yield GoF Pairwise Distinctions (Never Confuse These!)

| Confused Pair | Exact Architectural Difference |
| :--- | :--- |
| **State vs. Strategy** | **Identical UML class diagram**, different intent & control: In **Strategy**, the **client** explicitly chooses/swaps the algorithm (`setStrategy(new Card())`) and strategies don't know each other. In **State**, the **states/context transition automatically** through a lifecycle (`ctx.setState(new ShippedState())`). |
| **Adapter vs. Facade** | **Adapter** wraps **1 incompatible interface** to make it conform to an **existing expected `Target` interface** (no new simplified workflow). **Facade** invents a **brand-new simplified interface** hiding a **complex multi-class subsystem** (1 call triggers many subsystem calls). |
| **Composite vs. Decorator** | Both implement & hold the same `Component` interface: **Composite** holds a **`List<Component>` (1-to-many)** to build recursive part-whole trees; **Decorator** holds **1 `Component` (1-to-1)** to layer optional behavior dynamically. |
| **Simple Factory vs. Factory Method vs. Abstract Factory** | **Simple Factory:** 1 concrete helper method with `if/switch`. **Factory Method:** Abstract creator class delegates `create()` to subclasses. **Abstract Factory:** Interface producing **matched families** of multiple related products. |
