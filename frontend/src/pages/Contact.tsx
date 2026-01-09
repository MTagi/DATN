import { Mail, MessageCircle, MapPin } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

const ADDRESS_LABEL = "Học Viện công nghệ bưu chính viễn thông miền bắc";

export default function Contact() {
  return (
    <div className="space-y-6">
      <div className="space-y-2">
        <Badge variant="secondary" className="w-fit">
          Hỗ trợ
        </Badge>
        <h1 className="text-2xl font-bold">Trang liên hệ</h1>
        <p className="text-muted-foreground">
          Các kênh hỗ trợ nhanh dành cho giáo viên và quản trị viên.
        </p>
      </div>

      <div className="grid gap-6 md:grid-cols-2 md:items-stretch md:min-h-[calc(100vh-200px)]">
        <div className="space-y-4">
          <Card className="border-0 shadow-sm">
            <CardHeader className="pb-3">
              <div className="flex items-center gap-3">
                <div className="h-10 w-10 rounded-xl bg-primary/10 flex items-center justify-center">
                  <Mail className="h-5 w-5 text-primary" />
                </div>
                <div>
                  <CardTitle className="text-base">Email hỗ trợ</CardTitle>
                  <CardDescription className="text-sm">
                    <a href="mailto:thangtien1411@gmai.com" className="text-primary hover:underline">
                      thangtien1411@gmai.com
                    </a>
                  </CardDescription>
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-muted-foreground">
                Gửi yêu cầu hỗ trợ và mô tả rõ vấn đề gặp phải.
              </p>
            </CardContent>
          </Card>

          <Card className="border-0 shadow-sm">
            <CardHeader className="pb-3">
              <div className="flex items-center gap-3">
                <div className="h-10 w-10 rounded-xl bg-primary/10 flex items-center justify-center">
                  <MessageCircle className="h-5 w-5 text-primary" />
                </div>
                <div>
                  <CardTitle className="text-base">Facebook</CardTitle>
                  <CardDescription className="text-sm">
                    <a
                      href="https://www.facebook.com/sala.lee.549"
                      target="_blank"
                      rel="noreferrer"
                      className="text-primary hover:underline"
                    >
                      facebook.com/sala.lee.549
                    </a>
                  </CardDescription>
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-muted-foreground">
                Kênh liên hệ nhanh qua Facebook khi cần hỗ trợ gấp.
              </p>
            </CardContent>
          </Card>
        </div>

        <Card className="border-0 shadow-sm overflow-hidden flex flex-col">
          <CardHeader className="pb-3">
            <div className="flex items-center gap-2">
              <div className="h-9 w-9 rounded-lg bg-primary/10 flex items-center justify-center">
                <MapPin className="h-4 w-4 text-primary" />
              </div>
              <div>
                <CardTitle className="text-base">Địa chỉ</CardTitle>
                <CardDescription className="text-sm">{ADDRESS_LABEL}</CardDescription>
              </div>
            </div>
          </CardHeader>

          <CardContent className="pt-0 flex-1">
            <div className="rounded-xl overflow-hidden border h-full">
              <iframe
                title="Google Map"
                src="https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d238418.71365258348!2d105.48254589453127!3d20.980912999999987!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x3135accdd8a1ad71%3A0xa2f9b16036648187!2zSOG7jWMgdmnhu4duIEPDtG5nIG5naOG7hyBCxrB1IGNow61uaCB2aeG7hW4gdGjDtG5n!5e0!3m2!1svi!2sus!4v1767687069083!5m2!1svi!2sus"
                className="h-full w-full"
                loading="lazy"
                referrerPolicy="no-referrer-when-downgrade"
              />
            </div>
          </CardContent>
        </Card>

      </div>
    </div>
  );
}
