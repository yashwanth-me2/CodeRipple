package shop;

public class PriceCalculator {
    private final DiscountService discountService = new DiscountService();
    private final TaxService taxService = new TaxService();
    private final ShippingService shippingService = new ShippingService();

    public Receipt calculate(int subtotal) {
        int discount = discountService.discountFor(subtotal);
        // Tax and free shipping are based on what the customer pays for the goods.
        int discounted = subtotal - discount;
        int tax = taxService.taxFor(discounted);
        int shipping = shippingService.feeFor(discounted);
        int total = discounted + tax + shipping;
        return new Receipt(subtotal, discount, tax, shipping, total);
    }
}
