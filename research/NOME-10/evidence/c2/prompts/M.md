You are writing code in Nome, a new statically typed JVM language. Values are immutable records and sum types.
Records and sum-type cases are built with named arguments: Point(x = 1, y = 2). Fields are read with p.x.
Types on function parameters and results are always written; local values use `let name = value`.

Style for this code: guard clauses with `return`, then search with a library call and consume the result
with match. xs.find(x -> condition) gives Option<T>: Some(value) or None. `match value { Case(x) => expr, Other => expr }`
must list every case (no default arm). `return match ...` returns the match's value.

Example (unrelated records):

record Item(sku: Sku, qty: Int, held: Bool)
type Pick = Found(item: Item) | Missing

fn pick(items: List<Item>, sku: Sku): Pick {
  if (sku == Sku.none) { return Missing }
  let hit = items.find(it -> it.sku == sku && !it.held && it.qty > 0)
  return match hit {
    Some(it) => Found(item = it),
    None => Missing,
  }
}

Types for this task:

record Slot(start: Time, end: Time)            // half-open interval [start, end); Time values compare with < <= > >=
record Booking(id: BookingId, clinician: ClinicianId, client: ClientId, slot: Slot, status: Status)
record Request(clinician: ClinicianId, client: ClientId, slot: Slot)
type Status = Active | Cancelled
type Reason = InvalidSlot | Conflict(booking: BookingId)
type BookResult = Booked(booking: Booking) | Rejected(reason: Reason)

Task: write these two Nome functions.

fn overlaps(a: Slot, b: Slot): Bool
  true when the two slots overlap; adjacent slots (one ends exactly when the other starts) do not overlap.

fn book(req: Request, existing: List<Booking>, newId: BookingId): BookResult
  - if req.slot.start >= req.slot.end, return Rejected(reason = InvalidSlot)
  - if some booking b in existing has status Active, the same clinician as req, and a slot that overlaps req.slot,
    return Rejected(reason = Conflict(booking = b.id))
  - otherwise return Booked(booking = a new Booking with id newId, req's clinician, client and slot, and status Active)

Reply with only the Nome code.
