import type { HTMLAttributes } from "react";

import { cn } from "@/lib/utils";

interface AlertProps extends HTMLAttributes<HTMLDivElement> {
    variant?: "error" | "success" | "info";
}

export function Alert({
    className,
    variant = "info",
    ...props
}: AlertProps) {
    const styles = {
        error: "border-danger/35 bg-danger/10 text-danger",
        success: "border-brand/35 bg-brand/10 text-brand",
        info: "border-hairline bg-surface text-ink",
    };

    return (
        <div
            role="alert"
            className={cn(
                "rounded-md border px-4 py-3 text-sm leading-relaxed",
                styles[variant],
                className,
            )}
            {...props}
        />
    );
}