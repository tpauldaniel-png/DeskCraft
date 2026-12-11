
import type { AdjustStockFormData } from "../schemas/adjust-stock-form-schema";
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { AdjustStockForm } from "./adjust-stock-form";
import { useAdjustStock } from "../hooks/use-inventory";
import { useState } from "react";
import { isAxiosError } from "axios";
import type { ApiErrorResponse } from "@/types/api";

type AdjustStockDialogProps = {
    variant_id: string;
}

function createFormResponseError(error: unknown) {
    if (isAxiosError<ApiErrorResponse>(error)) {
        return(
            error.response?.data.error.message ??
            "Could not adjust the stock. Check the details and try again."
        )
    }
    return "Could not adjust the stock. Check the details and try again.";
}

export function AdjustStockDialog({ variant_id }: AdjustStockDialogProps) {
    const [open, setOpen] = useState(false);
    const adjustStockMutation = useAdjustStock();

    const handleSubmit = async (data: AdjustStockFormData) => {
        try {
            await adjustStockMutation.mutateAsync({
                variant_id,
                quantity_delta: data.quantity_delta,
                reason: data.reason,
            });
            setOpen(false);
        } catch (error) {
            // Error handling is done via the errorMessage variable
            console.error("Error adjusting stock:", error);
        }
    };

    function handleOpenChange(nextOpen: boolean) {
        setOpen(nextOpen);
        if (!nextOpen) {
            adjustStockMutation.reset();
        }
    }

    const errorMessage = adjustStockMutation.isError ? createFormResponseError(adjustStockMutation.error) : null;
    return (
        <Dialog open={open} onOpenChange={handleOpenChange}>
            <DialogTrigger render={<Button type="button">Adjust Stock</Button>} />
            <DialogContent>
                <DialogHeader>
                    <DialogTitle>Adjust Stock</DialogTitle>
                    <DialogDescription>Adjust the stock for this variant.</DialogDescription>
                </DialogHeader>

                {errorMessage && (
                    <p
                        role="alert"
                        className="rounded-b-lg border border-destructive/30 bg-destructive/10 px-4 py-3 text-sm text-destructive"
                    >
                        {errorMessage}   
                    </p>
                )}
                
                <AdjustStockForm
                    onSubmit={handleSubmit}
                    isPending={adjustStockMutation.isPending}
                    submitLabel="Adjust Stock"
                    loadingText="Adjusting..."
                />
            </DialogContent>
        </Dialog>
    );
}