import type { HTMLAttributes } from "react";

import { cn } from "@/lib/utils";

export function Card({ className, ...props }: HTMLAttributes<HTMLDivElement>) {
    return (
        <div
            className={cn(
                "rounded-[10px] border border-hairline bg-surface p-6",
                className,
            )}
            {...props}
        />
    );
}