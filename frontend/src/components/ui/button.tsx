import * as React from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

const buttonVariants = cva(
  "inline-flex items-center justify-center gap-2 whitespace-nowrap rounded-full text-sm font-bold transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-sky-400/60 disabled:pointer-events-none disabled:opacity-50",
  {
    variants: {
      variant: {
        default:
          "border-2 border-[#29251f] bg-[#c83a24] text-[#fff6e4] hover:bg-[#a52d1d] shadow-[2px_2px_0_#29251f]",
        cobalt:
          "border-2 border-[#29251f] bg-[#24786d] text-[#fff6e4] hover:bg-[#17615b]",
        secondary:
          "bg-navy-800 text-slate-100 border border-slate-700/80 hover:bg-navy-700 hover:border-slate-600",
        outline:
          "border-2 border-[#29251f] bg-transparent text-slate-200 hover:bg-navy-850",
        ghost: "text-slate-300 hover:bg-navy-850 hover:text-slate-50",
        destructive:
          "bg-rose-500/15 text-rose-300 border border-rose-500/30 hover:bg-rose-500/25",
      },
      size: {
        default: "h-10 px-4 py-2",
        sm: "h-8 px-3 text-xs",
        lg: "h-11 px-6 text-sm",
        icon: "h-9 w-9",
      },
    },
    defaultVariants: {
      variant: "default",
      size: "default",
    },
  }
);

export interface ButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement>,
    VariantProps<typeof buttonVariants> {}

export const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant, size, ...props }, ref) => (
    <button
      ref={ref}
      className={cn(buttonVariants({ variant, size, className }))}
      {...props}
    />
  )
);
Button.displayName = "Button";
