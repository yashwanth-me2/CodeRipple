package shop;

import static org.junit.jupiter.api.Assertions.*;

import org.junit.jupiter.api.Test;

class OrderServiceTest {
    private final OrderService service = new OrderService();

    @Test
    void emptyCartIsRejected() {
        assertThrows(IllegalArgumentException.class, () -> service.placeOrder(new Cart()));
    }

    @Test
    void orderTotalIncludesTaxAndShipping() {
        Cart cart = new Cart();
        cart.add(new Product("Book", 2000));
        assertEquals(2700, service.placeOrder(cart).getTotal());
    }

    @Test
    void largeOrderGetsADiscount() {
        Cart cart = new Cart();
        cart.add(new Product("Desk", 8000));
        cart.add(new Product("Chair", 4000));
        assertEquals(1200, service.placeOrder(cart).getDiscount());
    }
}
