package shop;

import static org.junit.jupiter.api.Assertions.*;

import org.junit.jupiter.api.Test;

class ShippingServiceTest {
    private final ShippingService service = new ShippingService();

    @Test
    void smallOrderPaysShipping() {
        assertEquals(500, service.feeFor(1000));
    }

    @Test
    void shippingIsChargedJustBelowTheLimit() {
        assertEquals(500, service.feeFor(4999));
    }

    @Test
    void shippingIsFreeAtTheLimit() {
        assertEquals(0, service.feeFor(5000));
    }

    @Test
    void shippingIsFreeAboveTheLimit() {
        assertEquals(0, service.feeFor(8000));
    }
}
