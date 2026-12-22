import { Link } from "react-router-dom";

import type { CartResponse } from "@/features/cart/types/cart";
import { formatCartMoney } from "@/features/cart/utils/cart-utils";


type CheckoutCartSummaryProps = {
    cart: CartResponse;
};

export function CheckoutCartSummary({ cart }: CheckoutCartSummaryProps) {
    return (
        <section
            className="rounded-2xl border bg-background p-6"
        >
            <div className="flex items-center justify-between gap-4">
                <h2 className="text-lg font-semibold">Your Items</h2>
                <Link
                    to="/cart"
                    className="text-sm font-medium text-primary transition-colors hover:text-primary/80"
                >
                    Edit cart
                </Link>
            </div>

            <ul className="mt-4 divide-y">
                {cart.items.map((item) => (
                    <li key={item.cart_item_id} className="flex justify-between gap-4 py-4">
                        <div>
                            <p className="font-medium">{item.product_name}</p>
                            <p className="text-sm text-muted-foreground">
                                SKU: {item.sku}
                            </p>
                            <p className="text-sm text-muted-foreground">
                                {item.quantity} x {formatCartMoney(item.current_unit_price)}
                            </p>
                        </div>

                        <p className="shrink-0 font-medium tabular-nums">
                            {formatCartMoney(item.line_total)}
                        </p>
                    </li>
                ))}
            </ul>
        </section>
    )
}