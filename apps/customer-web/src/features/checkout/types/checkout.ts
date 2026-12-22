

export type DeliveryOption = {
    delivery_option_id: string;
    name: string;
    description: string;
    price: string;
}

export type CheckoutPreviewParams = {
    address_id: string;
    delivery_option_id: string;
}

export type CheckoutPreviewResponse = {
    subtotal: string;
    delivery_charge: string;
    total: string;
}