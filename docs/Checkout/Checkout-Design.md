# DeskCraft — Day 79 Checkout Design

**Roadmap phase:** Checkout and Delivery  
**Day 79 goal:** Design the checkout service and server-calculated totals.  
**Deliverable:** A design to guide the delivery API, checkout page, validation, and checkout intent work on Days 80–84.

## 1. Purpose and boundary

Checkout turns a customer's current cart and selected delivery address into an authoritative summary. The backend reads current catalogue prices and calculates every amount. A customer request may identify an address and, once available, a delivery option; it must never supply a trusted unit price, subtotal, or final total.

This document describes the intended workflow. It does not claim that a checkout endpoint, delivery pricing, checkout intent, or payment flow has already been implemented.

## 2. Existing DeskCraft building blocks

| Building block | Existing behavior relevant to checkout |
| --- | --- |
| Customer authentication | The backend authenticates the user through its HttpOnly cookie flow. |
| Cart | The cart belongs to a user, reads current active variant/product/category data, and calculates `line_total = current_unit_price × quantity` and a `cart_subtotal` with `Decimal`. |
| Saved addresses | Customers can save addresses and mark a default. Checkout can preselect the default, but the backend must verify ownership of the submitted address ID. |
| Inventory | `available_stock = stock_on_hand - stock_reserved`; missing inventory means zero available. A read-only availability check does not reserve stock. |
| Reservations | The reservation service creates temporary stock reservations with expiry and has release/expiry operations. It is not yet connected to checkout. |

## 3. Proposed checkout preview

The customer opens checkout after adding products to the cart. The frontend requests a summary using the authenticated session and the selected saved address. After Day 80 adds delivery options, it also sends the chosen option ID. The backend then:

1. Reads the authenticated customer's cart; rejects an empty cart.
2. Loads the current variant prices and quantities from the cart flow; it does not trust amounts stored in browser state.
3. Verifies that the selected address belongs to this customer.
4. Calculates each line total and the subtotal using `Decimal`.
5. Once Day 80 defines delivery options, obtains the delivery charge from the server-side rule for the selected option.
6. Returns the itemized amounts and the final total for display.

**Proposed interface (for design discussion):** `POST /api/v1/checkout/preview` with an address ID and, after Day 80, a delivery option ID. Authentication identifies the cart owner. The exact route and schema can be finalized when the checkout service is implemented.

### Example response shape

```json
{
  "items": [
    {
      "variant_id": "<uuid>",
      "quantity": 2,
      "unit_price": "500.00",
      "line_total": "1000.00"
    }
  ],
  "address_id": "<uuid>",
  "subtotal": "1000.00",
  "delivery_charge": "<server-calculated amount>",
  "total": "<subtotal plus delivery charge>"
}
```

The placeholder amounts remain undefined until the Day 80 delivery rule is chosen. Returning money as decimal strings preserves exact values in JSON. The response shape is a proposal, not an existing API contract.

## 4. Money rules

For every cart line:

`line_total = current_variant_unit_price × quantity`

Then:

`subtotal = sum(line_total for all cart lines)`  
`total = subtotal + delivery_charge`

Use `Decimal` on the backend for all calculations. Define a consistent two-decimal rounding and smallest-currency-unit conversion policy before connecting Razorpay. Do not silently add tax, discounts, or other charges: if introduced later, document and itemize each one in both the calculation and response.

A preview is informative, not a price lock. If a variant price or the cart changes before the customer places the order, final validation must recalculate from the current server data. The final confirmed order should preserve the prices actually charged as order-item snapshots.


- Standard delivery costs ₹60.00 per order, regardless of cart quantity or subtotal. The backend supplies this amount.

## 5. Ownership, availability, and errors

| Situation | Intended behavior |
| --- | --- |
| No authenticated customer | Reject the checkout request. |
| Empty cart | Return a clear error and direct the customer back to the cart. |
| Address ID belongs to another customer or does not exist | Reject the address selection without exposing the other customer's details. |
| Inactive or missing variant/product | Do not quote it as a purchasable item; ask the customer to review the cart. |
| Price or availability changes after preview | Recalculate and validate at the final checkout step; show the updated result or an actionable error. |
| Requested quantity exceeds available stock | Reject final placement with item-level feedback; do not create a successful intent or payment request. |






