package office;

import java.time.LocalDate;

/** Puts clients on a waitlist. Same method name as AppointmentService, another type. */
public class WaitlistService {
    public long book(long clientId, LocalDate date) {
        return clientId * 1000 + date.getDayOfMonth();
    }
}
