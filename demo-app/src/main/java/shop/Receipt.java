package shop;

public class Receipt {
    private final int subtotal;
    private final int discount;
    private final int tax;
    private final int shipping;
    private final int total;

    public Receipt(int subtotal, int discount, int tax, int shipping, int total) {
        this.subtotal = subtotal;
        this.discount = discount;
        this.tax = tax;
        this.shipping = shipping;
        this.total = total;
    }

    public int getSubtotal() {
        return subtotal;
    }

    public int getDiscount() {
        return discount;
    }

    public int getTax() {
        return tax;
    }

    public int getShipping() {
        return shipping;
    }

    public int getTotal() {
        return total;
    }
}
