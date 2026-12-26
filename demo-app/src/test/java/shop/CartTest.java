package shop;

import static org.junit.jupiter.api.Assertions.*;

import org.junit.jupiter.api.Test;

class CartTest {
    @Test
    void newCartIsEmpty() {
        assertTrue(new Cart().isEmpty());
    }

    @Test
    void cartWithAProductIsNotEmpty() {
        Cart cart = new Cart();
        cart.add(new Product("Pen", 100));
        assertFalse(cart.isEmpty());
    }

    @Test
    void subtotalAddsAllPrices() {
        Cart cart = new Cart();
        cart.add(new Product("Pen", 100));
        cart.add(new Product("Bag", 3000));
        assertEquals(3100, cart.subtotal());
    }
}
