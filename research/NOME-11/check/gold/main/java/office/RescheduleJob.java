package office;

import java.time.LocalDate;
import java.time.LocalTime;

public class RescheduleJob {
    public long rebook(AppointmentService s, long practiceId, long clientId, LocalDate day) {
        // Intake sessions run long: book(practice, client, day, 9:00, 90)
        return s.bookWithLength(practiceId, clientId, day, LocalTime.of(9, 0), 90);
    }
}
