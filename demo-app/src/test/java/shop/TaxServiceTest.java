package shop;

import static org.junit.jupiter.api.Assertions.*;

import org.junit.jupiter.api.Test;

class TaxServiceTest {
    private final TaxService service = new TaxService();

    @Test
    void taxIsTenPercent() {
        assertEquals(100, service.taxFor(1000));
    }

    @Test
    void fractionOfAYenIsDropped() {
        assertEquals(9, service.taxFor(99));
    }

    @Test
    void noTaxOnZero() {
        assertEquals(0, service.taxFor(0));
    }
}
