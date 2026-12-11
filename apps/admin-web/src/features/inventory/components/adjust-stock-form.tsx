import { useForm, type SubmitHandler } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { adjustStockFormSchema, type AdjustStockFormData } from "../schemas/adjust-stock-form-schema";

import { Field, FieldError, FieldGroup, FieldLabel} from "@/components/ui/field";
import { Input } from "@/components/ui/input";
import { LoadingButton } from "@/components/shared/loading-button";
import { Textarea } from "@/components/ui/textarea";


type AdjustStockFormProps = {
    onSubmit: SubmitHandler<AdjustStockFormData>;
    isPending: boolean;
    submitLabel: string;
    loadingText: string;
    initialValues?: AdjustStockFormData;
}

export function AdjustStockForm({
    onSubmit,
    isPending,
    submitLabel,
    loadingText,
    initialValues,
}: AdjustStockFormProps) {

    const {
        register,
        handleSubmit,
        formState: { errors, isSubmitting },
    } = useForm<AdjustStockFormData>({
        resolver: zodResolver(adjustStockFormSchema),
        defaultValues: initialValues ?? {
            quantity_delta: 0,
            reason: "",
        }
    });

    const isLoading = isPending || isSubmitting;

    return (
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
            <FieldGroup>
                <Field>
                    <FieldLabel htmlFor="quantity_delta">Quantity Delta:</FieldLabel>
                    <Input
                        id="quantity_delta"
                        type="number"
                        aria-invalid={Boolean(errors.quantity_delta)}
                        placeholder="Enter quantity delta"
                        className="h-11"
                        {...register("quantity_delta", { valueAsNumber: true })}
                    />
                    {errors.quantity_delta && (
                        <FieldError errors={[errors.quantity_delta]} />
                    )}
                </Field>

                <Field>
                    <FieldLabel htmlFor="reason">Reason:</FieldLabel>
                    <Textarea   
                        id="reason"
                        aria-invalid={Boolean(errors.reason)}
                        placeholder="Enter reason for stock adjustment"
                        className="h-24"
                        {...register("reason")}
                    />
                    {errors.reason && (
                        <FieldError errors={[errors.reason]} />
                    )}
                </Field>
            </FieldGroup>   
            <LoadingButton
                type="submit"
                isLoading={isLoading}
                loadingText={loadingText}
                className="w-full"
            >
                {submitLabel}
            </LoadingButton>
        </form>
    );
}