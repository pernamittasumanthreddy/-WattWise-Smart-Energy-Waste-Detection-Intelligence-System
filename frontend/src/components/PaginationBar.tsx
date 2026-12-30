import React from "react";
import { ChevronLeft, ChevronRight } from "lucide-react";

export const PaginationBar: React.FC<{
  page: number;
  totalPages: number;
  onPageChange: (next: number) => void;
}> = ({ page, totalPages, onPageChange }) => (
  <nav aria-label="Pagination" className="flex items-center justify-between gap-3 pt-3 text-xs text-sage-600">
    <span className="tabular-nums">Page {page} of {Math.max(1, totalPages)}</span>
    <div className="flex gap-1.5">
      <button
        type="button"
        disabled={page <= 1}
        onClick={() => onPageChange(page - 1)}
        className="inline-flex items-center gap-1 rounded-lg border border-sage-200 bg-white px-2.5 py-1 disabled:opacity-40 hover:bg-ivory-50"
      >
        <ChevronLeft className="w-3.5 h-3.5" /> Prev
      </button>
      <button
        type="button"
        disabled={page >= totalPages}
        onClick={() => onPageChange(page + 1)}
        className="inline-flex items-center gap-1 rounded-lg border border-sage-200 bg-white px-2.5 py-1 disabled:opacity-40 hover:bg-ivory-50"
      >
        Next <ChevronRight className="w-3.5 h-3.5" />
      </button>
    </div>
  </nav>
);
