# Evaluation results

Written by `evaluation/run.py`. Do not edit by hand.

Bugs made by fixed rules: 21. **Every number in this table is calculated on the same 21 bugs**: those that compile, finish within 60 seconds, make at least one test fail and have a Gemini answer.

| Method | Bugs caught | Failing tests found | Tests skipped |
|---|---|---|---|
| CodeRipple | 21 of 21 | 72 of 72 | 56.0% |
| Name rule | 21 of 21 | 34 of 72 | 82.5% |
| Gemini | 21 of 21 | 65 of 72 | 81.6% |
| Run all tests | 21 of 21 | 72 of 72 | 0.0% |

## Bugs not in the table

- **Did not compile: 0**
- **Took too long: 0**
- **No test noticed: 0**
- **No Gemini answer: 0**

## What each method missed

- **CodeRipple:** nothing
- **Name rule:** tests of 16 bugs
  - bug 1 (`products.add(product);` → line deleted): OrderServiceTest.largeOrderGetsADiscount, OrderServiceTest.orderTotalIncludesTaxAndShipping
  - bug 2 (`int sum = 0;` → `int sum = 1;`): OrderServiceTest.orderTotalIncludesTaxAndShipping
  - bug 3 (`sum += product.getPrice();` → `sum -= product.getPrice();`): OrderServiceTest.largeOrderGetsADiscount, OrderServiceTest.orderTotalIncludesTaxAndShipping
  - bug 5 (`private static final int PERCENT = 10;` → `private static final int PERCENT = 11;`): OrderServiceTest.largeOrderGetsADiscount, PriceCalculatorTest.largeOrderIsDiscountedBeforeTax
  - bug 7 (`return subtotal * PERCENT / 100;` → `return subtotal * PERCENT * 100;`): OrderServiceTest.largeOrderGetsADiscount, PriceCalculatorTest.largeOrderIsDiscountedBeforeTax
  - bug 8 (`return subtotal * PERCENT / 100;` → `return subtotal / PERCENT / 100;`): OrderServiceTest.largeOrderGetsADiscount, PriceCalculatorTest.largeOrderIsDiscountedBeforeTax
  - bug 9 (`return subtotal * PERCENT / 100;` → `return subtotal * PERCENT / 101;`): OrderServiceTest.largeOrderGetsADiscount, PriceCalculatorTest.largeOrderIsDiscountedBeforeTax
  - bug 10 (`return 0;` → `return 1;`): OrderServiceTest.orderTotalIncludesTaxAndShipping, PriceCalculatorTest.mediumOrderShipsFree, PriceCalculatorTest.smallOrderAddsTaxAndShipping
  - bug 12 (`int total = discounted + tax + shipping;` → `int total = discounted + tax - shipping;`): OrderServiceTest.orderTotalIncludesTaxAndShipping
  - bug 13 (`int total = discounted + tax + shipping;` → `int total = discounted - tax + shipping;`): OrderServiceTest.orderTotalIncludesTaxAndShipping
  - bug 15 (`private static final int FEE = 500;` → `private static final int FEE = 501;`): OrderServiceTest.orderTotalIncludesTaxAndShipping, PriceCalculatorTest.smallOrderAddsTaxAndShipping
  - bug 17 (`return 0;` → `return 1;`): PriceCalculatorTest.largeOrderIsDiscountedBeforeTax, PriceCalculatorTest.mediumOrderShipsFree
  - bug 18 (`private static final int PERCENT = 10;` → `private static final int PERCENT = 11;`): OrderServiceTest.orderTotalIncludesTaxAndShipping, PriceCalculatorTest.largeOrderIsDiscountedBeforeTax, PriceCalculatorTest.mediumOrderShipsFree, PriceCalculatorTest.smallOrderAddsTaxAndShipping
  - bug 19 (`return amount * PERCENT / 100;` → `return amount * PERCENT * 100;`): OrderServiceTest.orderTotalIncludesTaxAndShipping, PriceCalculatorTest.largeOrderIsDiscountedBeforeTax, PriceCalculatorTest.mediumOrderShipsFree, PriceCalculatorTest.smallOrderAddsTaxAndShipping
  - bug 20 (`return amount * PERCENT / 100;` → `return amount / PERCENT / 100;`): OrderServiceTest.orderTotalIncludesTaxAndShipping, PriceCalculatorTest.largeOrderIsDiscountedBeforeTax, PriceCalculatorTest.mediumOrderShipsFree, PriceCalculatorTest.smallOrderAddsTaxAndShipping
  - bug 21 (`return amount * PERCENT / 100;` → `return amount * PERCENT / 101;`): OrderServiceTest.orderTotalIncludesTaxAndShipping, PriceCalculatorTest.largeOrderIsDiscountedBeforeTax, PriceCalculatorTest.mediumOrderShipsFree, PriceCalculatorTest.smallOrderAddsTaxAndShipping
- **Gemini:** tests of 4 bugs
  - bug 5 (`private static final int PERCENT = 10;` → `private static final int PERCENT = 11;`): DiscountServiceTest.discountStartsAtTheLimit
  - bug 10 (`return 0;` → `return 1;`): OrderServiceTest.orderTotalIncludesTaxAndShipping, PriceCalculatorTest.mediumOrderShipsFree, PriceCalculatorTest.smallOrderAddsTaxAndShipping
  - bug 15 (`private static final int FEE = 500;` → `private static final int FEE = 501;`): ShippingServiceTest.shippingIsChargedJustBelowTheLimit, ShippingServiceTest.smallOrderPaysShipping
  - bug 18 (`private static final int PERCENT = 10;` → `private static final int PERCENT = 11;`): TaxServiceTest.fractionOfAYenIsDropped
- **Run all tests:** nothing

Test names Gemini made up (ignored): 0

## Every bug used

Tests picked out of 21.

| Bug | Class | Change | Failed | CodeRipple | Name rule | Gemini |
|---|---|---|---|---|---|---|
| 1 | Cart | `products.add(product);` → line deleted | 4 | 4 | 3 | 4 |
| 2 | Cart | `int sum = 0;` → `int sum = 1;` | 2 | 4 | 3 | 7 |
| 3 | Cart | `sum += product.getPrice();` → `sum -= product.getPrice();` | 3 | 4 | 3 | 7 |
| 4 | DiscountService | `private static final int LARGE_ORDER = 10000;` → `private static final int LARGE_ORDER = 10001;` | 1 | 11 | 4 | 1 |
| 5 | DiscountService | `private static final int PERCENT = 10;` → `private static final int PERCENT = 11;` | 4 | 11 | 4 | 3 |
| 6 | DiscountService | `if (subtotal >= LARGE_ORDER) {` → `if (subtotal > LARGE_ORDER) {` | 1 | 11 | 4 | 2 |
| 7 | DiscountService | `return subtotal * PERCENT / 100;` → `return subtotal * PERCENT * 100;` | 4 | 11 | 4 | 4 |
| 8 | DiscountService | `return subtotal * PERCENT / 100;` → `return subtotal / PERCENT / 100;` | 4 | 11 | 4 | 4 |
| 9 | DiscountService | `return subtotal * PERCENT / 100;` → `return subtotal * PERCENT / 101;` | 4 | 11 | 4 | 4 |
| 10 | DiscountService | `return 0;` → `return 1;` | 5 | 11 | 4 | 2 |
| 11 | PriceCalculator | `int discounted = subtotal - discount;` → `int discounted = subtotal + discount;` | 1 | 7 | 4 | 1 |
| 12 | PriceCalculator | `int total = discounted + tax + shipping;` → `int total = discounted + tax - shipping;` | 2 | 7 | 4 | 4 |
| 13 | PriceCalculator | `int total = discounted + tax + shipping;` → `int total = discounted - tax + shipping;` | 4 | 7 | 4 | 4 |
| 14 | ShippingService | `private static final int FREE_FROM = 5000;` → `private static final int FREE_FROM = 5001;` | 1 | 11 | 4 | 1 |
| 15 | ShippingService | `private static final int FEE = 500;` → `private static final int FEE = 501;` | 4 | 11 | 4 | 2 |
| 16 | ShippingService | `if (amount >= FREE_FROM) {` → `if (amount > FREE_FROM) {` | 1 | 11 | 4 | 2 |
| 17 | ShippingService | `return 0;` → `return 1;` | 4 | 11 | 4 | 6 |
| 18 | TaxService | `private static final int PERCENT = 10;` → `private static final int PERCENT = 11;` | 6 | 10 | 3 | 5 |
| 19 | TaxService | `return amount * PERCENT / 100;` → `return amount * PERCENT * 100;` | 6 | 10 | 3 | 6 |
| 20 | TaxService | `return amount * PERCENT / 100;` → `return amount / PERCENT / 100;` | 6 | 10 | 3 | 6 |
| 21 | TaxService | `return amount * PERCENT / 100;` → `return amount * PERCENT / 101;` | 5 | 10 | 3 | 6 |

## Read this before quoting the numbers

- The demo app is tiny and simple. These results may not hold for a large system.
- Each bug is one small change in one place. Real changes are often bigger.
- Gemini means one small model on one date (gemini-3.5-flash-lite on 2026-12-26), asked once per bug. Another model, prompt or day could give other answers.
- Picking more tests makes a miss less likely, so read "found" together with "skipped".
