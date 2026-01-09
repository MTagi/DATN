import { ReactNode } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Separator } from "@/components/ui/separator";
import { LucideIcon } from "lucide-react";

interface DetailItem {
  label: string;
  value: ReactNode;
  icon?: LucideIcon;
}

interface DetailSection {
  title: string;
  icon?: LucideIcon;
  items: DetailItem[];
  badge?: {
    label: string;
    variant?: "default" | "secondary" | "destructive" | "outline";
  };
}

interface DetailViewProps {
  sections: DetailSection[];
  actions?: ReactNode;
  className?: string;
}

export function DetailView({ sections, actions, className }: DetailViewProps) {
  return (
    <div className={className}>
      <div className="grid gap-6 lg:grid-cols-2">
        {sections.map((section, index) => (
          <Card key={index}>
            <CardHeader>
              <div className="flex items-center justify-between">
                <CardTitle className="flex items-center gap-2">
                  {section.icon && <section.icon className="h-5 w-5 text-primary" />}
                  {section.title}
                </CardTitle>
                {section.badge && (
                  <Badge variant={section.badge.variant || "default"}>
                    {section.badge.label}
                  </Badge>
                )}
              </div>
            </CardHeader>
            <CardContent>
              <dl className="space-y-4">
                {section.items.map((item, itemIndex) => (
                  <div key={itemIndex}>
                    <dt className="text-sm font-medium text-muted-foreground flex items-center gap-2">
                      {item.icon && <item.icon className="h-4 w-4" />}
                      {item.label}
                    </dt>
                    <dd className="mt-1 text-sm font-semibold">{item.value || "—"}</dd>
                    {itemIndex < section.items.length - 1 && (
                      <Separator className="mt-4" />
                    )}
                  </div>
                ))}
              </dl>
            </CardContent>
          </Card>
        ))}
      </div>
      {actions && (
        <div className="mt-6 flex justify-end gap-2">{actions}</div>
      )}
    </div>
  );
}
