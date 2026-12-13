package office;

import java.time.LocalDate;
import java.time.LocalTime;

public class BookingFormController {
    private final AppointmentService appointments;
    private final WaitlistService waitlist;

    public BookingFormController(AppointmentService appointments, WaitlistService waitlist) {
        this.appointments = appointments;
        this.waitlist = waitlist;
    }

    public long submit(long practiceId, long clientId, LocalDate date, LocalTime start, int minutes, boolean full) {
        if (full) {
            return waitlist.book(clientId, date);
        }
        if (minutes == 0) {
            return appointments.book(practiceId, clientId, date, start);
        }
        return appointments.bookWithLength(practiceId, clientId, date, start, minutes);
    }
}
