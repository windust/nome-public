```nome
module Booking

type Status = Booked | Rescheduled | Cancelled
record Slot(date: Int, start: Int, end: Int)
record Appointment(id: Int, client: Int, slot: Slot, status: Status, note: String)

fn moveTo(a: Appointment, t: Int): Appointment {
  let originalLength: Int = a.slot.end - a.slot.start
  let newEnd: Int = t + originalLength
  let newSlot: Slot = a.slot.with(start = t, end = newEnd)
  return a.with(slot = newSlot, status = Rescheduled)
}
```
