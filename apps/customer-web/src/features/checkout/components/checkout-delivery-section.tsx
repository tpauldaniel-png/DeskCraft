import { formatCartMoney } from "@/features/cart/utils/cart-utils";

import type { DeliveryOption } from "../types/checkout";

type CheckoutDeliverySectionProps = {
    deliveryOptions: DeliveryOption[];
    selectedDeliveryOptionId: string;
    onSelectDeliveryOption: (deliveryOptionId: string) => void;
};



export function CheckoutDeliverySection({
    deliveryOptions,
    selectedDeliveryOptionId,
    onSelectDeliveryOption,
}: CheckoutDeliverySectionProps) {
    return (
        <section className="rounded-2xl border bg-background p-6">
            <h2 className="text-lg font-semibold">Delivery Options</h2>
            {deliveryOptions.length === 0 ? (
                <p className="mt-4 text-sm text-muted-foreground">
                    No delivery options available.
                </p>
            ) : (
                <fieldset className="mt-4 space-y-3">
            
                <legend className="sr-only">Select a delivery option</legend>
                {deliveryOptions.map((option) => (
                    <label
                        key={option.delivery_option_id}
                        className="flex cursor-pointer gap-3 rounded-xl border p-4 has-checked:border-primary has-checked:bg-primary/5"
                    >
                        <input
                            type="radio"
                            name="checkout-delivery-options"
                            value={option.delivery_option_id}
                            checked={selectedDeliveryOptionId === option.delivery_option_id}
                            onChange={() => onSelectDeliveryOption(option.delivery_option_id)}
                            className="mt-1"
                        />

                        <span className="text-sm">
                            <span className="block font-medium">{option.name}</span>
                            <span className="mt-1 block text-muted-foreground">
                                {option.description}
                                <br />
                                {formatCartMoney(option.price)}
                            </span>
                        </span>
                    </label>
                ))}
                </fieldset>
            )}
        </section>
    );
}
