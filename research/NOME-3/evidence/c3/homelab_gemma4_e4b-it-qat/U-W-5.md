module Booking

type Status = Booked | Rescheduled | Cancelled
record Slot(date: Int, start: Int, end: Int)
record Appointment(id: Int, client: Int, slot: Slot, status: Status, note: String)

fn moveTo(a: Appointment, t: Int): Appointment {
  let duration: Int = a.slot.end - a.slot.start
  let new_end: Int = t + duration
  let new_slot: Slot = Slot(date = a.slot.date, start = t, end = new_end)
  return a.with(slot = new_slot, status = Rescheduled)
}
