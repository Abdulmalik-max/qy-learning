import { cva, type VariantProps } from "class-variance-authority";
import type { HTMLAttributes } from "react";

import { cn } from "@/lib/utils";

const badgeVariants = cva(
    "inline-flex items-center rounded-md border px-2.5 py-0.5 text-xs font-medium tracking-wide",
    {
        variants: {
            variant: {
                neutral: "border-hairline bg-surface text-ink-muted",
                brand: "border-brand/30 bg-brand/10 text-brand",
                accent: "border-accent/40 bg-accent/15 text-ink",
                sage: "border-sage/50 bg-sage/20 text-ink",
                danger: "border-danger/35 bg-danger/10 text-danger",
            },
        },
        defaultVariants: {
            variant: "neutral",
        },
    },
);

export interface BadgeProps
    extends HTMLAttributes<HTMLSpanElement>,
    VariantProps<typeof badgeVariants> { }

export function Badge({ className, variant, ...props }: BadgeProps) {
    return (
        <span className={cn(badgeVariants({ variant }), className)} {...props} />
    );
}