import {House,LayoutGrid, ShoppingBag, PackageSearch, FileText, Truck } from "lucide-react";


import { Sidebar, SidebarContent, 
    SidebarHeader, SidebarFooter,
    SidebarMenu, SidebarMenuItem, 
    SidebarMenuButton, 
    SidebarGroup,
    SidebarGroupLabel,
    SidebarGroupContent} from "../ui/sidebar"; 
import { NavLink, useLocation } from "react-router-dom";
import DeskCraftLogo from "@/assets/dc-logo.webp";




const navItems = [
    {title: "Dashboard", url: "/dashboard", icon: House},
    {title: "Categories", url: "/categories", icon: LayoutGrid},
    {title: "Products", url: "/products", icon: ShoppingBag},
    {title: "Inventory", url: "/inventory", icon: PackageSearch},
    {title: "Orders", url: "#", icon: FileText},
    {title: "Shipping", url: "#", icon: Truck},
]


type AdminSidebarProps = {
    admin : {
        first_name: string | null;
        email: string;
    };
};



export function AdminSidebar({admin}: AdminSidebarProps) {

    const location = useLocation();

    const adminName = admin.first_name?.trim() || "Administrator"





    return(
        <Sidebar collapsible="icon">
            <SidebarHeader>
                <SidebarMenu>
                    <SidebarMenuItem>
                        <SidebarMenuButton size="lg" tooltip="DeskCraft admin" render={<NavLink to="/dashboard" />}>
                            <img src={DeskCraftLogo} alt="" aria-hidden="true" className="size-25 shrink-0 rounded-md object-contain"  />
                            <span className="rounded-md bg-secondary px-2 py-1 text-xs font-medium text-secondary-foreground">Admin</span>
                        </SidebarMenuButton>
                    </SidebarMenuItem>
                </SidebarMenu>
            </SidebarHeader>

            <SidebarContent>
                <SidebarGroup>
                    <SidebarGroupLabel>
                        Management
                    </SidebarGroupLabel>
                    <SidebarGroupContent>
                        <SidebarMenu>
                            {navItems.map((item) => {
                                const isActive = location.pathname === item.url;
                                return(
                                    <SidebarMenuItem key={item.url}>
                                        <SidebarMenuButton
                                            isActive={isActive}
                                            tooltip={item.title}
                                            render={<NavLink to={item.url} />}
                                        >
                                            <item.icon aria-hidden="true" />
                                            <span>{item.title}</span>

                                        </SidebarMenuButton>
                                    </SidebarMenuItem>
                                );
                            })}
                        </SidebarMenu>
                    </SidebarGroupContent>
                </SidebarGroup>
            </SidebarContent>

            <SidebarFooter>
                <div className="min-w-0 px-2 py-2 group-data-[collapsible=icon]:hidden">
                    <p className="truncate text-sm font-medium">
                        {adminName}
                    </p>
                    <p className="truncate text-xs text-sidebar-foreground/70">
                        {admin.email}
                    </p>

                </div>
                
            </SidebarFooter>
        </Sidebar>
    );
}