```nome
module Booking

type Status = Booked | Rescheduled | Cancelled
record Slot(date: Int, start: Int, end: Int)
record Appointment(id: Int, client: Int, slot: Slot, status: Status, note: String)

fn moveTo(a: Appointment, t: Int): Appointment {
  let original_slot = a.slot
  let duration = original_slot.end - original_slot.start
  let new_slot = original_slot.with(start = t, end = t + duration)
  return a.with(slot = new_slot, status = Rescheduled)
}
```
