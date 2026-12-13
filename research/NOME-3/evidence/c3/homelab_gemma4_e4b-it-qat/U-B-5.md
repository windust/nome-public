module Booking

type Status = Booked | Rescheduled | Cancelled
record Slot(date: Int, start: Int, end: Int)
record Appointment(id: Int, client: Int, slot: Slot, status: Status, note: String)

fn moveTo(a: Appointment, t: Int): Appointment {
  return a.edit {
    status = Rescheduled
    slot = a.slot.edit {
      start = t
      end = t + (a.slot.end - a.slot.start)
    }
  }
}
