import { Button } from "@/components/ui/button";
import { formatCartMoney, getCartErrorMessage } from "@/features/cart/utils/cart-utils";

import type { CheckoutPreviewResponse } from "../types/checkout";


type CheckoutOrderSummaryProps = {
    cartSubtotal: string;
    preview: CheckoutPreviewResponse | null;
    ready: boolean;
    loading: boolean;
    error: Error | null;
    onRetry: () => void;
    
}

export function CheckoutOrderSummary({
    cartSubtotal,
    preview,
    ready,
    loading,
    error,
    onRetry,
}: CheckoutOrderSummaryProps) {
    return (
        <aside className="rounded-2xl border bg-background p-6">
            <h2 className="text-lg font-semibold">Order Summary</h2>

            <dl className="mt-6 space-y-4 text-sm">
                <div className="flex items-center justify-between gap-4">
                    <dt>Subtotal</dt>
                    <dd className="font-medium tabular-nums">
                        {formatCartMoney(preview?.subtotal ?? cartSubtotal)}
                    </dd>
                </div>
                <div className="flex items-center justify-between gap-4">
                    <dt>Delivery</dt>
                    <dd className="font-medium tabular-nums">
                        {preview? formatCartMoney(preview.delivery_charge) : "-"}
                    </dd>
                </div>

                <div className="flex justify-between gap-4 border-t pt-4 text-base font-medium">
                    <dt>Estimated Total</dt>
                    <dd className="tabular-nums">
                        {preview ? formatCartMoney(preview.total) : "-"}
                    </dd>
                </div>
            </dl>

            <div className="mt-5 text-sm text-muted-foreground">
                {!ready && <p>Select an address and delivery option to see the estimated total.</p>}
                {ready && loading && <p>Calculating estimated total...</p>}
                {ready && !loading && error && (
                    <div className="flex flex-col gap-2">
                        <p className="text-destructive">{getCartErrorMessage(error)}</p>
                        <Button variant="outline" size="sm" onClick={onRetry}>
                            Retry
                        </Button>
                    </div>
                )}

            </div>
        </aside>
    )
}