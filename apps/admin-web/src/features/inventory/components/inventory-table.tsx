import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import type { Inventory } from "../types/inventory";
import { AdjustStockDialog } from "./adjust-stock-dialog";

type InventoryTableProps = {
    items: Inventory[];
}

export function InventoryTable({ items }: InventoryTableProps) {
    return (
        <div className="overflow-x-auto rounded-xl border">
            <Table>
                <TableHeader>
                    <TableRow>
                        <TableHead>Product</TableHead>
                        <TableHead>SKU</TableHead>
                        <TableHead className="text-right">On hand</TableHead>
                        <TableHead className="text-right">Reserved</TableHead>
                        <TableHead className="text-right">Available</TableHead>
                        <TableHead className="text-right">Action</TableHead>
                    </TableRow>
                </TableHeader>
                <TableBody>
                    {items.map((item) => (
                        <TableRow key={item.variant_id}>
                            <TableCell className="font-medium">{item.product_name}</TableCell>
                            <TableCell>{item.sku ?? "-"}</TableCell>
                            <TableCell className="text-right tabular-nums">{item.stock_on_hand}</TableCell>
                            <TableCell className="text-right tabular-nums">{item.stock_reserved}</TableCell>
                            <TableCell className="text-right tabular-nums">{item.available_stock}</TableCell>
                            <TableCell className="text-right">
                                <AdjustStockDialog variant_id={item.variant_id} />
                            </TableCell>
                        </TableRow>
                    ))}
                </TableBody>
            </Table>
        </div>
    )
}