package shop;

import static org.junit.jupiter.api.Assertions.*;

import org.junit.jupiter.api.Test;

class DiscountServiceTest {
    private final DiscountService service = new DiscountService();

    @Test
    void noDiscountForSmallOrder() {
        assertEquals(0, service.discountFor(3000));
    }

    @Test
    void noDiscountJustBelowTheLimit() {
        assertEquals(0, service.discountFor(9999));
    }

    @Test
    void discountStartsAtTheLimit() {
        assertEquals(1000, service.discountFor(10000));
    }

    @Test
    void discountIsTenPercent() {
        assertEquals(2500, service.discountFor(25000));
    }
}
