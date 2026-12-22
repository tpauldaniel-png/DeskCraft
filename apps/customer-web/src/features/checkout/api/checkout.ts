import { apiClient } from "@/lib/api-client";

import type { CheckoutPreviewParams, CheckoutPreviewResponse, DeliveryOption } from "../types/checkout";


export async function getDeliveryOptions(signal?: AbortSignal): Promise<DeliveryOption[]> {
    const response = await apiClient.get<DeliveryOption[]>("api/v1/delivery-options", { signal });
    return response.data;
}

export async function getCheckoutPreview(params: CheckoutPreviewParams, signal?: AbortSignal): Promise<CheckoutPreviewResponse> {
    const response = await apiClient.post<CheckoutPreviewResponse>("api/v1/checkout/preview", params, { signal });
    return response.data;
}