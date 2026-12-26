package shop;

public class DiscountService {
    private static final int LARGE_ORDER = 10000;
    private static final int PERCENT = 10;

    public int discountFor(int subtotal) {
        if (subtotal >= LARGE_ORDER) {
            return subtotal * PERCENT / 100;
        }
        return 0;
    }
}
