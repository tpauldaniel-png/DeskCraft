import { useQuery } from "@tanstack/react-query";

import { getCheckoutPreview, getDeliveryOptions } from "../api/checkout";
import type { CheckoutPreviewParams } from "../types/checkout";


export const checkoutKeys = {
    deliveryOptions: ["checkout","delivery-options"] as const,
    preview: (
        userId: string | null,
        params: CheckoutPreviewParams | null,
        cartRevision: number | null

    ) =>[
        "checkout",
        "preview",
        userId,
        params?.address_id ?? null,
        params?.delivery_option_id ?? null,
        cartRevision
    ] as const,
}


export function useCheckoutPreview(
    userId: string | null | undefined,
    params: CheckoutPreviewParams | null,
    cartRevision: number | null
) {
    return useQuery({
        queryKey: checkoutKeys.preview(userId ?? null, params, cartRevision),

        enabled: Boolean(userId && params && cartRevision !== null),

        queryFn: ({signal}) => {
            if (!params) {
                throw new Error("Missing checkout preview params");
            }
            return getCheckoutPreview(params, signal);
        },

        retry: false,
    })
}

export function useDeliveryOptions() {
    return useQuery({
        queryKey: checkoutKeys.deliveryOptions,
        queryFn: ({signal}) => getDeliveryOptions(signal),
    });
}