
import {  useState } from "react";
import {Link, Navigate} from "react-router-dom";

import { Button } from "@/components/ui/button";
import { useAddresses } from "@/features/addresses/hooks/use-address";
import { useCart } from "@/features/cart/hooks/use-cart";
import { useCurrentUser } from "@/features/auth/hooks/use-current-user";

import { CheckoutAddressSection } from "@/features/checkout/components/checkout-address-section";
import { CheckoutCartSummary } from "@/features/checkout/components/checkout-cart-summary";
import { CheckoutOrderSummary } from "@/features/checkout/components/checkout-order-summary";
import { useCheckoutPreview, useDeliveryOptions } from "@/features/checkout/hooks/use-checkout";
import { CheckoutDeliverySection } from "@/features/checkout/components/checkout-delivery-section";

import type { CheckoutPreviewParams } from "@/features/checkout/types/checkout";



const pageClassName = "mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8 py-10";




export function CheckoutPage() {


    const currentUser = useCurrentUser();
    const userId = currentUser.data?.user_id;


    const cartQuery = useCart(userId);
    const addressesQuery = useAddresses(userId);
    const deliveryQuery = useDeliveryOptions();

    const [addressChoice, setAddressChoice] = useState<string | null>(null);
    const [deliveryChoice, setDeliveryChoice] = useState<string | null>(null);


    const addresses = addressesQuery.data ?? [];
    const deliveryOptions = deliveryQuery.data ?? [];

    const selectedAddressId = addresses.find((address) => address.address_id === addressChoice)?.address_id ?? 
        addresses.find((address) => address.is_default)?.address_id ?? 
        addresses[0]?.address_id ?? null;

    const selectedDeliveryOptionId = deliveryOptions.find((option) => option.delivery_option_id === deliveryChoice)?.delivery_option_id ??
        deliveryOptions.find((option) => option.name.toLowerCase() === "standard")?.delivery_option_id ??
        deliveryOptions[0]?.delivery_option_id ?? null;

    const previewParams: CheckoutPreviewParams | null = 
        cartQuery.isSuccess &&
        cartQuery.data.items.length > 0 &&
        addressesQuery.isSuccess &&
        deliveryQuery.isSuccess &&
        selectedAddressId &&
        selectedDeliveryOptionId
            ? {
                address_id: selectedAddressId,
                delivery_option_id: selectedDeliveryOptionId,
            }
            : null;
    
    const previewQuery = useCheckoutPreview(
        userId,
        previewParams,
        cartQuery.isSuccess ? cartQuery.dataUpdatedAt : null,
    )

    if (currentUser.isPending) {
        return (
            <div className={pageClassName}>
                Loading...
            </div>
        );
    }

    if (currentUser.isError) {
        return(
            <section className={pageClassName}>
                <p className="text-destructive">Error loading user data. Please try again later.</p>
                <Button variant="outline" className="mt-4" onClick={() => void currentUser.refetch()}>
                    Retry
                </Button>
            </section>
        )
    }
            
        
    if (!userId) {
        return <Navigate to="/login" replace state={{ from: "/checkout" }} />;
    }

    if (cartQuery.isPending){
        return (
            <div className={pageClassName}>
                Loading cart...
            </div>
        );
    }
    
    if (cartQuery.isError || !cartQuery.data) {
        return (
            <section className={pageClassName}>
                <p className="text-destructive">Error loading cart. Please try again later.</p>
                <Button variant="outline" className="mt-4" onClick={() => void cartQuery.refetch()}>
                    Retry
                </Button>
            </section>
        );
    }

    if (cartQuery.data.items.length === 0) {
        return (
            <section className={pageClassName}>
                <p>Your cart is empty. Please add items to your cart before proceeding to checkout.</p>
                <Link to="/products" className="text-primary underline">
                    Browse Products
                </Link>
            </section>
        );
    }

    const previewLoading = 
        Boolean(previewParams) &&
        (cartQuery.isFetching || 
            previewQuery.isPending ||
            previewQuery.isFetching 
        );
    
    const currentPreview = 
        previewParams &&
        previewQuery.isSuccess &&
        !previewLoading ? previewQuery.data : null;

    
    return (
        <section className={pageClassName}>
            <header className="mb-8">
                <h1 className="text-3xl font-semibold tracking-tight sm:text-4xl">Checkout</h1>
                <p className="mt-2 text-sm text-muted-foreground">
                    Review your order and select your delivery options before proceeding to payment.
                </p>
            </header>

            <div className="grid items-start gap-6 lg:grid-cols-[minmax(0,1fr)_340px] lg:gap-8">
                <div className="space-y-6 ">
                    <CheckoutCartSummary cart={cartQuery.data} />

                    {addressesQuery.isPending ? (
                        <p>Loading your addresses...</p>
                    ) : addressesQuery.isError || !addressesQuery.data ? (
                        <section className="rounded-2xl border bg-background p-6">
                            <p className="text-destructive">Error loading addresses. Please try again later.</p>
                            <Button variant="outline" className="mt-4" onClick={() => void addressesQuery.refetch()}>
                                Retry
                            </Button>
                        </section>
                    ) : (
                        <CheckoutAddressSection
                            addresses={addressesQuery.data}
                            selectedId={selectedAddressId}
                            onSelect={setAddressChoice}
                        />
                    )}
                    

                    {deliveryQuery.isPending ? (
                        <p>Loading delivery options...</p>
                    ) : deliveryQuery.isError || !deliveryQuery.data ? (
                        <section className="rounded-2xl border bg-background p-6">
                            <p className="text-destructive">Error loading delivery options. Please try again later.</p>
                            <Button variant="outline" className="mt-4" onClick={() => void deliveryQuery.refetch()}>
                                Retry
                            </Button>
                        </section>
                    ) : (
                        <CheckoutDeliverySection
                            deliveryOptions={deliveryQuery.data}
                            selectedDeliveryOptionId={selectedDeliveryOptionId}
                            onSelectDeliveryOption={setDeliveryChoice}
                        />
                    )}
                </div>

                <CheckoutOrderSummary
                    cartSubtotal={cartQuery.data.cart_subtotal}
                    preview={currentPreview}
                    ready={Boolean(previewParams)}
                    loading={previewLoading}
                    error={previewQuery.isError ? previewQuery.error : null}
                    onRetry={() => void previewQuery.refetch()}
                />
            </div>
        </section>
    );
}
           










    