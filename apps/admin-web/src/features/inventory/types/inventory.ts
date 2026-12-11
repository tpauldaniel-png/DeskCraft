

export type Inventory = {
    product_name: string;
    variant_id: string;
    sku: string;
    stock_on_hand: number;
    stock_reserved: number;
    available_stock: number;
}

export type InventoryListResponse = {
    items: Inventory[];
    total: number;
    page: number;
    page_size: number;
}

export type StockAdjustmentRequest = {
    variant_id: string;
    quantity_delta: number;
    reason: string;
}

export type StockAdjustmentResult = {
    variant_id: string;
    stock_on_hand: number;
    stock_reserved: number;
    available_stock: number;
    quantity_delta: number;
    inventory_movement_id: string;
}
