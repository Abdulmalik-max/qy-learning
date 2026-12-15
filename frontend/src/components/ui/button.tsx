import { cva, type VariantProps } from "class-variance-authority";
import type { ButtonHTMLAttributes } from "react";

import { cn } from "@/lib/utils";

const buttonVariants = cva(
    "inline-flex items-center justify-center gap-2 rounded-md text-sm font-medium transition-colors duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent focus-visible:ring-offset-2 focus-visible:ring-offset-canvas disabled:pointer-events-none disabled:opacity-55 cursor-pointer",
    {
        variants: {
            variant: {
                primary: "bg-brand text-[#FAF8F3] hover:bg-brand-hover",
                outline:
                    "border border-hairline bg-elevated text-ink hover:border-brand hover:text-brand",
                ghost: "text-ink-muted hover:bg-surface hover:text-ink",
                subtle: "bg-surface text-ink hover:bg-surface/80 border border-hairline",
            },
            size: {
                sm: "h-9 px-3.5 text-xs",
                md: "h-11 px-5",
                lg: "h-12 px-6 text-base",
            },
        },
        defaultVariants: {
            variant: "primary",
            size: "md",
        },
    },
);

export interface ButtonProps
    extends ButtonHTMLAttributes<HTMLButtonElement>,
    VariantProps<typeof buttonVariants> { }

export function Button({ className, variant, size, ...props }: ButtonProps) {
    return (
        <button
            className={cn(buttonVariants({ variant, size }), className)}
            {...props}
        />
    );
}