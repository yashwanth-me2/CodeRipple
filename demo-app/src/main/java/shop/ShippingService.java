package shop;

public class ShippingService {
    private static final int FREE_FROM = 5000;
    private static final int FEE = 500;

    public int feeFor(int amount) {
        if (amount >= FREE_FROM) {
            return 0;
        }
        return FEE;
    }
}
