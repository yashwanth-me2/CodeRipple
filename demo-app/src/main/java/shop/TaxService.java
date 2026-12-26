package shop;

public class TaxService {
    private static final int PERCENT = 10;

    public int taxFor(int amount) {
        // Integer division drops fractions of a yen, which favours the customer.
        return amount * PERCENT / 100;
    }
}
