module Booking

type Status = Booked | Rescheduled | Cancelled
record Slot(date: Int, start: Int, end: Int)
record Appointment(id: Int, client: Int, slot: Slot, status: Status, note: String)

fn moveTo(a: Appointment, t: Int): Appointment {
  return a.with(id = a.id, client = a.client, slot = a.slot.with(start = t, end = t + (a.slot.end - a.slot.start)), status = Rescheduled, note = a.note)
}
