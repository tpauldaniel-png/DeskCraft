import {Link} from "react-router-dom";
import { CircleX, TriangleAlert } from "lucide-react";


import {
    Card,
    CardContent,
    CardDescription,
    CardHeader,
    CardTitle,
} from "@/components/ui/card";

import { Button } from "@/components/ui/button";
import { useStockSummary } from "../features/inventory/hooks/use-inventory";



export function AdminDashboardPage(){
    const stockQuery = useStockSummary(5);
    return(
        <div className="space-y-6 p-6">
            <div >
                <h1 className="text-2xl font-semibold">Dashboard</h1>
                <p className="text-muted-foreground">
                    Monitor Inventory that needs attention.
                </p>
            </div>

            {stockQuery.isError && (
                <div
                    role="alert"
                    className="flex items-center gap-3 rounded-lg border p-4"
                >
                    <span>Could not load stock counts.</span>
                    <Button
                        variant="outline"
                        size="sm"
                        onClick={() => void stockQuery.refetch()}
                    >
                        Retry
                    </Button>
                </div>
            )}   

            <section
                className="grid gap-4 sm:grid-cols-2"
            >
                <Card>
                    <CardHeader className="flex flex-row items-start justify-between gap-4">
                        <div className="space-y-1">
                            <CardTitle >
                                Out of Stock
                            </CardTitle>
                            <CardDescription>
                                Active Variants with no available stock.
                            </CardDescription>
                        </div>
                        <CircleX className="size-5 shrink-0 text-destructive" />
                    </CardHeader>
                    <CardContent>
                        <p className="text-3xl font-semibold tabular-nums">
                            {stockQuery.isPending 
                                ? "..."
                                : stockQuery.isError
                                    ? "..."
                                    : stockQuery.data.out_of_stock}
                        </p>
                    </CardContent>
                </Card>

                <Card>
                    <CardHeader className="flex flex-row items-start justify-between gap-4">
                        <div className="space-y-1">
                            <CardTitle >
                                Low Stock
                            </CardTitle>
                            <CardDescription>
                                Active Variants with 1-{stockQuery.data?.threshold ?? 5} available stock.
                            </CardDescription>
                        </div>
                        <TriangleAlert className="size-5 shrink-0 text-amber-600" />
                    </CardHeader>

                    <CardContent>
                        <p className="text-3xl font-semibold tabular-nums">
                            {stockQuery.isPending 
                                ? "..."
                                : stockQuery.isError
                                    ? "..."
                                    : stockQuery.data.low_stock}
                        </p>
                    </CardContent>
                </Card>
            </section>

            <Link
                to="/inventory"
                className="inline-block text-sm font-medium text-primary underline-offset-4 hover:underline"
            >
                View Inventory
            </Link>
        </div>
    )
}


