import {Button} from "@/components/ui/button";
import {Input} from "@/components/ui/input";

type InventoryFiltersProps = {
    search: string;
    onSearchChange: (value: string) => void;
}

export function InventoryFilters({ search, onSearchChange }: InventoryFiltersProps) {
    return (
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
            <label htmlFor="inventory-search" className="sr-only">Search Inventory</label>
            <Input
                id="inventory-search"
                type="search"
                value={search}
                onChange={(e) => onSearchChange(e.target.value)}
                placeholder="Search Inventory"
                className="h-11 sm:max-w-md"
            />
            {search.length > 0 && (
                <Button
                    type="button"
                    variant="outline"
                    onClick={() => onSearchChange("")}
                >
                    Clear Search
                </Button>
            )}
        </div>
    )
}