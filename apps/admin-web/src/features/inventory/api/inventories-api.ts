import { apiClient } from "@/lib/api-client";
import type {
    InventoryListResponse,
    StockAdjustmentRequest,
    StockAdjustmentResult,
} from "../types/inventory";


export async function listInventory(
    page: number,
    page_size: number,
    search?: string
): Promise<InventoryListResponse> {
    const response = await apiClient.get<InventoryListResponse>("/api/v1/inventory", {
        params: {
            page,
            page_size,
            search,
        },
    });
    return response.data;
}


export async function adjustStock(
    adjustmentData: StockAdjustmentRequest
): Promise<StockAdjustmentResult> {
    const response = await apiClient.post<StockAdjustmentResult>(
        "/api/v1/inventory/adjust-stock",
        adjustmentData
    );
    return response.data;
}

export type StockSummary = {
    out_of_stock: number;
    low_stock: number;
    threshold: number;
}

export async function getStockSummary(threshold: number = 5): Promise<StockSummary> {
    const response = await apiClient.get<StockSummary>("/api/v1/inventory/stock-summary", {
        params: {
            threshold,
        },
    });
    return response.data;
}