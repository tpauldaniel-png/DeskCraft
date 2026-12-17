
export type StockStatus = "out" | "low" | "healthy";

export function getStockStatus(
    availableStock: number,
    lowStockThreshold: number = 5,
): StockStatus {
    if (availableStock <= 0) {
        return "out";
    }
    if (availableStock <= lowStockThreshold) {
        return "low";
    }
    return "healthy";
}