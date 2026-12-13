module Booking

type Status = Booked | Rescheduled | Cancelled
record Slot(date: Int, start: Int, end: Int)
record Appointment(id: Int, client: Int, slot: Slot, status: Status, note: String)

fn moveTo(a: Appointment, t: Int): Appointment {
  let original_length: Int = a.slot.end - a.slot.start
  let new_end: Int = t + original_length
  return a.with(slot.start = t, slot.end = new_end, status = Rescheduled)
}
