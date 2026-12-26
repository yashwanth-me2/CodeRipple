package shop;

public class OrderService {
    private final PriceCalculator priceCalculator = new PriceCalculator();

    public Receipt placeOrder(Cart cart) {
        if (cart.isEmpty()) {
            throw new IllegalArgumentException("Cannot order an empty cart");
        }
        return priceCalculator.calculate(cart.subtotal());
    }
}
