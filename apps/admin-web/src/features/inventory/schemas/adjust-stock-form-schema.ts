import { z} from "zod";


export const adjustStockFormSchema = z.object({
    quantity_delta: z.number().int().min(-1000000, "Quantity delta must be greater than or equal to -1000000").max(1000000, "Quantity delta must be less than or equal to 1000000"),
    reason: z.string().trim().min(1, "Reason is required").max(500, "Reason must not exceed 500 characters"),
});

export type AdjustStockFormData = z.infer<typeof adjustStockFormSchema>;