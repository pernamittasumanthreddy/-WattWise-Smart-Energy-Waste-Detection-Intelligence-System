import React from "react";
import { AlertTriangle, RefreshCw } from "lucide-react";

interface State {
  hasError: boolean;
  message: string;
}

export class ErrorBoundary extends React.Component<{ children: React.ReactNode }, State> {
  state: State = { hasError: false, message: "" };

  static getDerivedStateFromError(error: Error): State {
    return { hasError: true, message: error?.message || "An unexpected UI error occurred." };
  }

  componentDidCatch(error: Error, info: React.ErrorInfo) {
    console.error("WattWise UI ErrorBoundary:", error, info);
  }

  handleReset = () => {
    this.setState({ hasError: false, message: "" });
  };

  render() {
    if (this.state.hasError) {
      return (
        <div className="min-h-screen flex items-center justify-center bg-ivory-100 p-6">
          <div className="max-w-md w-full rounded-2xl bg-white border border-sage-200 shadow-elevated p-8 text-center">
            <div className="mx-auto mb-4 flex h-12 w-12 items-center justify-center rounded-2xl bg-red-50 text-red-600">
              <AlertTriangle className="w-6 h-6" />
            </div>
            <h1 className="font-display text-xl font-bold text-forest-900">Something went wrong</h1>
            <p className="mt-2 text-sm text-sage-600">{this.state.message}</p>
            <div className="mt-6 flex justify-center gap-3">
              <button
                onClick={this.handleReset}
                className="inline-flex items-center gap-2 rounded-xl bg-forest-900 px-4 py-2 text-sm font-medium text-ivory-50 hover:bg-forest-800 transition"
              >
                <RefreshCw className="w-4 h-4" /> Try again
              </button>
              <a
                href="/"
                className="inline-flex items-center rounded-xl border border-sage-200 px-4 py-2 text-sm font-medium text-charcoal-900 hover:bg-ivory-50 transition"
              >
                Go Home
              </a>
            </div>
          </div>
        </div>
      );
    }
    return this.props.children;
  }
}
