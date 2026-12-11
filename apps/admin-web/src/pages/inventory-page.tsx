import { useState } from "react";

import { Button } from "@/components/ui/button";
import { InventoryFilters } from "@/features/inventory/components/inventory-fliters";
import { InventoryTable } from "@/features/inventory/components/inventory-table";
import { useInventoryList } from "@/features/inventory/hooks/use-inventory";

const PAGE_SIZE = 10;


export function InventoryPage() {

    const [page, setPage] = useState(1);
    const [searchInput, setSearchInput] = useState("");

    const inventoryQuery = useInventoryList(page, PAGE_SIZE, searchInput);
    const total = inventoryQuery.data?.total ?? 0;
    const totalPages = Math.max(1, Math.ceil(total / PAGE_SIZE));

    function handleSearchChange(value: string) {
        setSearchInput(value);
        setPage(1);
    }



    return (
        <div className="space-y-6 p-6">
            <div>
                <h1 className="text-2xl font-semibold">Inventory</h1>
                <p className="text-muted-foreground text-sm">Manage your product inventory, including stock levels and availability.</p>
            </div>

            <InventoryFilters search={searchInput} onSearchChange={handleSearchChange} />

            {inventoryQuery.isPending ? (
                <p className="text-muted-foreground text-sm">Loading inventory...</p>
            ): inventoryQuery.isError ? (
                    <div role="alert" className="space-y-3 rounded-xl border p-6">
                        <p className="text-sm text-destructive">Error loading inventory.</p>
                        <Button type="button" onClick={() => inventoryQuery.refetch()}>Retry</Button>
                    </div>
                ) : inventoryQuery.data?.items.length === 0 ? (
                    <p className="text-muted-foreground text-sm">No inventory items found.</p>
                ) : (
                    <InventoryTable items={inventoryQuery.data?.items ?? []} />
                )

            }
                    
            {inventoryQuery.data && total > 0 && (
                <div className="flex items-center justify-between gap-4">
                    <p className="text-sm text-muted-foreground">
                        Page {page} of {totalPages} ({total} Variants)
                    </p>

                    <div className="flex gap-2">
                        <Button
                            type="button"
                            variant="outline"
                            disabled={page <= 1}
                            onClick={() => setPage((currentPage) => currentPage - 1)}
                        >
                            Previous
                        </Button>
                        <Button
                            type="button"
                            variant="outline"
                            disabled={page >= totalPages}
                            onClick={() => setPage((currentPage) => currentPage + 1)}
                        >
                            Next
                        </Button>
                    </div>
                </div>

            )}       

            
        </div>
    );
}