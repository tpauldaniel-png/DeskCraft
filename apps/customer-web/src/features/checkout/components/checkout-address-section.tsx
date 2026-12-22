import { Link } from "react-router-dom";

import type { AddressResponse } from "@/features/addresses/types/address";

type CheckoutAddressSectionProps = {
    addresses: AddressResponse[];
    selectedId: string | null;
    onSelect: (addressId: string) => void;
}



export function CheckoutAddressSection({
    addresses,
    selectedId,
    onSelect
}: CheckoutAddressSectionProps){
    return (
        <section className="rounded-2xl bg-background p-6">
            <div className="flex items-center justify-between gap-4">
                <h2 className="text-lg font-semibold">Delivery Address</h2>
                <Link
                    to="/addresses"
                    className="text-sm font-medium text-primary transition-colors hover:text-primary/80"
                >
                    Manage addresses
                </Link>
            </div>

            {addresses.length === 0 ? (
                <p className="mt-4 text-sm text-muted-foreground">
                    No addresses found. Please add an address to continue.
                </p>
            ) : (
                <fieldset className="mt-4 space-y-3">
                    <legend className="sr-only">Select a delivery address</legend>
                    {addresses.map((address) => (
                        <label
                            key={address.address_id}
                            className="flex cursor-pointer gap-3 rounded-xl border p-4 has-checked:border-primary has-checked:bg-primary/5"
                        >
                            <input
                                type="radio"
                                name="checkout-addresses"
                                value={address.address_id}
                                checked={selectedId === address.address_id}
                                onChange={() => onSelect(address.address_id)}
                                className="mt-1"
                            />

                            <span className="text-sm">
                                <span className="block font-medium">
                                    {address.recipient_name}
                                    {address.is_default && (
                                        <span className="ml-2 text-xs text-muted-foreground">
                                            Default
                                        </span>
                                    )}
                                </span>

                                <span className="mt-1 block text-muted-foreground">
                                    {address.address_line1}
                                    {address.address_line2 && `${address.address_line2}, `}
                                    <br />
                                    {address.city}, {address.state} {address.postal_code}
                                    <br />
                                    {address.phone_number}
                                </span>
                            </span>

                        </label>
                    ))}
                </fieldset>
            )}
        </section>
    )
}