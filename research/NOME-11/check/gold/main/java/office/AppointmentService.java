package office;

import java.time.LocalDate;
import java.time.LocalTime;

/** Books appointments. */
public class AppointmentService {
    private long nextId = 1;

    // Default length: 50 minutes. Callers that know the length use book(..., minutes).
    public long book(long practiceId, long clientId, LocalDate date, LocalTime start) {
        return bookWithLength(practiceId, clientId, date, start, 50);
    }

    public long bookWithLength(long practiceId, long clientId, LocalDate date, LocalTime start, int minutes) {
        System.out.println("book(" + practiceId + ", " + clientId + ") for " + minutes + " min");
        return nextId++;
    }
}
