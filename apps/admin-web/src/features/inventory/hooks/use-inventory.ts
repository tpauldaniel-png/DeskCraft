
import type {
    InventoryListResponse,
    StockAdjustmentRequest,
    StockAdjustmentResult,
} from "../types/inventory";

import { listInventory, adjustStock, getStockSummary } from "../api/inventories-api";

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";

const inventoryKeys = {
    all: ["inventory"] as const,
    list: (page: number, pageSize: number, search?: string) => ["inventory", "list", page, pageSize, search?.trim() ?? ""] as const,
    summary: (threshold: number) => ["inventory", "summary", threshold] as const,
};



export function useInventoryList(page: number, pageSize: number, search?: string) {
    return useQuery<InventoryListResponse>({
        queryKey: inventoryKeys.list(page, pageSize, search),
        queryFn: () => listInventory(page, pageSize, search),
    });
}

export function useAdjustStock() {
    const queryClient = useQueryClient();

    return useMutation<
    StockAdjustmentResult,
    Error,
    StockAdjustmentRequest
    >({
        mutationFn: adjustStock,
        onSuccess: async () => {
            await queryClient.invalidateQueries({
                queryKey: inventoryKeys.all,
            });
        },
    });
}

export function useStockSummary(threshold: number = 5) {
    return useQuery({
        queryKey: inventoryKeys.summary(threshold),
        queryFn: () => getStockSummary(threshold),
        refetchInterval: 60000, // Refetch every 60 seconds
    });
}