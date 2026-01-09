import { ArrowUp, ArrowDown, Minus } from "lucide-react";
import { cn } from "@/lib/utils";

interface TrendIndicatorProps {
  value: number;
  label?: string;
  showIcon?: boolean;
  className?: string;
}

export function TrendIndicator({
  value,
  label,
  showIcon = true,
  className,
}: TrendIndicatorProps) {
  const isPositive = value > 0;
  const isNeutral = value === 0;

  return (
    <div
      className={cn(
        "inline-flex items-center gap-1 rounded-full px-2 py-1 text-xs font-medium",
        isNeutral && "bg-muted text-muted-foreground",
        isPositive && "bg-success/10 text-success",
        !isPositive && !isNeutral && "bg-destructive/10 text-destructive",
        className
      )}
    >
      {showIcon && (
        <>
          {isNeutral && <Minus className="h-3 w-3" />}
          {isPositive && <ArrowUp className="h-3 w-3" />}
          {!isPositive && !isNeutral && <ArrowDown className="h-3 w-3" />}
        </>
      )}
      <span>
        {isPositive && "+"}
        {value}%
      </span>
      {label && <span className="text-muted-foreground ml-1">{label}</span>}
    </div>
  );
}
