Nome is a small statically typed language. `fn` declares a function, `record` a record, `type A = B | C` a closed sum type, and `switch` must handle every case. A qualified name is Module.declaration, for example Booking.schedule.

A `requirement` declares a named rule. `enforces <requirement>` above a declaration links it to that rule; the compiler checks that the named requirement exists. `reports:` names the result variant the rule rejects with; the compiler lists every declaration that builds or matches that variant.

File booking.nome:
```
module Booking

record Slot(start: Time, end: Time)
record Request(slot: Slot, patient: PatientId, note: String)
type BookResult = Booked(id: BookingId) | Rejected(reason: Reason)

requirement booking.duration {
  text: "Limits on how long an appointment lasts."
  reports: Reasons.InvalidSlot
}

fn legacyCheck(slot: Slot): Bool {
  let minutes: Int = minutesBetween(slot.start, slot.end)
  return slot.end > slot.start && minutes <= 240
}

enforces booking.duration
fn validate(request: Request): Bool {
  if (request.slot.end <= request.slot.start) {
    return false
  }
  let minutes: Int = minutesBetween(request.slot.start, request.slot.end)
  return minutes <= 240
}

fn book(request: Request, existing: List<Booking>, id: BookingId): BookResult {
  if (!validate(request)) {
    return Rejected(reason = InvalidSlot)
  }
  for (b in existing) {
    if (overlaps(b.slot, request.slot)) {
      return Rejected(reason = Conflict(booking = b.id))
    }
  }
  log("booking " + str(id) + " for " + str(request.patient))
  return Booked(id = id)
}

fn schedule(clinic: Clinic, request: Request, existing: List<Booking>): BookResult {
  let id: BookingId = nextId(existing)
  return book(request, existing, id)
}

enforces booking.duration
fn rebook(clinic: Clinic, old: Booking, slot: Slot, existing: List<Booking>): BookResult {
  let minutes: Int = minutesBetween(slot.start, slot.end)
  if (slot.end <= slot.start || minutes > 240) {
    return Rejected(reason = InvalidSlot)
  }
  let others: List<Booking> = without(existing, old.id)
  for (b in others) {
    if (overlaps(b.slot, slot)) {
      return Rejected(reason = Conflict(booking = b.id))
    }
  }
  log("rebooked " + str(old.id))
  return Booked(id = old.id)
}
```

File reasons.nome:
```
module Reasons

type Reason = InvalidSlot | Conflict(booking: BookingId)

fn describe(r: Reason): String {
  return switch (r) {
    case InvalidSlot -> "an appointment must end after it starts and last at most 4 hours";
    case Conflict(b) -> "conflicts with booking " + str(b);
  }
}

fn httpStatus(r: Reason): Int {
  return switch (r) {
    case InvalidSlot -> 400;
    case Conflict(b) -> 409;
  }
}
```


Compiler report for booking.duration (reports Reasons.InvalidSlot); declarations that build or match
InvalidSlot: Booking.book, Booking.rebook, Reasons.describe, Reasons.httpStatus


Change request: appointments now last at least 15 and at most 180 minutes. A too-short or too-long request is rejected as an invalid slot.

List every declaration you must change to implement this change request, and no others. Answer with a line `TARGETS:` followed by one qualified name per line (Module.declaration). Write nothing else.
