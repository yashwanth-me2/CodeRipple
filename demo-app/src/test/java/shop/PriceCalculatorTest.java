package shop;

import static org.junit.jupiter.api.Assertions.*;

import org.junit.jupiter.api.Test;

class PriceCalculatorTest {
    private final PriceCalculator calculator = new PriceCalculator();

    @Test
    void smallOrderAddsTaxAndShipping() {
        Receipt receipt = calculator.calculate(1000);
        assertEquals(100, receipt.getTax());
        assertEquals(500, receipt.getShipping());
        assertEquals(1600, receipt.getTotal());
    }

    @Test
    void mediumOrderShipsFree() {
        assertEquals(6600, calculator.calculate(6000).getTotal());
    }

    @Test
    void largeOrderIsDiscountedBeforeTax() {
        Receipt receipt = calculator.calculate(20000);
        assertEquals(2000, receipt.getDiscount());
        assertEquals(1800, receipt.getTax());
        assertEquals(19800, receipt.getTotal());
    }

    @Test
    void receiptKeepsTheSubtotal() {
        assertEquals(20000, calculator.calculate(20000).getSubtotal());
    }
}
