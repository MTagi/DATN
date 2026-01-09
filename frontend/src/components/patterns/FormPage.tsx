import { ReactNode } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Separator } from "@/components/ui/separator";

interface FormSection {
  title: string;
  description?: string;
  fields: ReactNode;
}

interface FormPageProps {
  sections: FormSection[];
  actions?: ReactNode;
  className?: string;
}

export function FormPage({ sections, actions, className }: FormPageProps) {
  return (
    <div className={className}>
      {sections.map((section, index) => (
        <Card key={index} className={index > 0 ? "mt-6" : ""}>
          <CardHeader>
            <CardTitle>{section.title}</CardTitle>
            {section.description && (
              <CardDescription>{section.description}</CardDescription>
            )}
          </CardHeader>
          <CardContent className="space-y-6">
            {section.fields}
            {actions && index === sections.length - 1 && (
              <>
                <Separator />
                <div className="flex justify-end gap-2">{actions}</div>
              </>
            )}
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
