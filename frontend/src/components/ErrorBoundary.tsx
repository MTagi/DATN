import { Component, ReactNode } from "react";

type Props = { children: ReactNode };
type State = { error: Error | null };

export class ErrorBoundary extends Component<Props, State> {
  constructor(props: Props) {
    super(props);
    this.state = { error: null };
  }

  static getDerivedStateFromError(error: Error) {
    return { error };
  }

  componentDidCatch(error: Error, info: unknown) {
    console.error("Unexpected UI error", error, info);
  }

  render() {
    if (this.state.error) {
      return (
        <div className="flex min-h-screen flex-col items-center justify-center gap-3 bg-slate-50 p-6 text-center">
          <h1 className="text-2xl font-bold text-destructive">Đã xảy ra lỗi không mong muốn</h1>
          <p className="max-w-xl text-muted-foreground">
            Vui lòng tải lại trang hoặc liên hệ quản trị viên nếu lỗi tiếp diễn.
          </p>
        </div>
      );
    }
    return this.props.children;
  }
}
