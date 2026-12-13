package office;

import java.time.LocalDate;
import java.time.LocalTime;

public class AppointmentServiceTest {
    public static void main(String[] args) {
        AppointmentService s = new AppointmentService();
        LocalDate d = LocalDate.of(2026, 12, 14);
        long a = s.book(1, 2, d, LocalTime.of(10, 0));
        long b = s.bookWithLength(1, 3, d, LocalTime.of(11, 0), 30);
        long w = new WaitlistService().book(4, d);
        if (a != 1 || b != 2 || w != 4014) throw new AssertionError(a + " " + b + " " + w);
        System.out.println("ok");
    }
}
