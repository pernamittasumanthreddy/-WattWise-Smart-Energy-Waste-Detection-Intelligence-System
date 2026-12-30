import React, { useEffect, useState } from "react";
import { Download, FileSpreadsheet, Upload } from "lucide-react";
import { api, extractApiError } from "@/services/api";
import { useToast } from "@/hooks/useToast";
import { Building, DatasetImport } from "@/types";
import { downloadBlob, formatDateTime } from "@/utils/format";
import { Badge, Button, Card, PageHeader, Select, statusVariant } from "@/components/ui";

export const ImportsPage: React.FC = () => {
  const toast = useToast();
  const [imports, setImports] = useState<DatasetImport[]>([]);
  const [buildings, setBuildings] = useState<Building[]>([]);
  const [building, setBuilding] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [isSynthetic, setIsSynthetic] = useState(false);
  const [notes, setNotes] = useState("");
  const [uploading, setUploading] = useState(false);
  const [selectedImport, setSelectedImport] = useState<DatasetImport | null>(null);

  const load = async () => {
    try {
      const [iRes, bRes] = await Promise.all([
        api.get("/energy/imports/?page_size=50"),
        api.get("/buildings/?page_size=100"),
      ]);
      setImports(iRes.data.results || []);
      setBuildings(bRes.data.results || []);
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) {
      toast.push("Please select a CSV or Excel file.", "error");
      return;
    }
    setUploading(true);
    try {
      const fd = new FormData();
      fd.append("file", file);
      if (building) fd.append("building", building);
      fd.append("is_synthetic", String(isSynthetic));
      if (notes) fd.append("notes", notes);
      const { data } = await api.post<DatasetImport>("/energy/imports/", fd, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      toast.push(
        `Imported ${data.imported_rows} rows (${data.duplicate_rows} duplicates skipped, ${data.failed_rows} errors).`,
        data.failed_rows > 0 ? "info" : "success"
      );
      setFile(null);
      setNotes("");
      setSelectedImport(data);
      load();
    } catch (err) {
      toast.push(extractApiError(err, "Upload failed."), "error");
    } finally {
      setUploading(false);
    }
  };

  const downloadTemplate = async () => {
    try {
      const { data } = await api.get("/energy/readings/sample_template/", { responseType: "blob" });
      downloadBlob(data, "wattwise_energy_template.csv");
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Dataset Imports (CSV & Excel)"
        subtitle="Upload electricity consumption files with automatic column normalization, validation, duplicate detection, and row-level error reporting."
        actions={
          <Button variant="secondary" onClick={downloadTemplate}>
            <Download className="w-4 h-4" /> Sample CSV Template
          </Button>
        }
      />

      <Card className="p-6">
        <form onSubmit={handleUpload} className="space-y-4">
          <div className="grid md:grid-cols-3 gap-4 items-end">
            <label className="block space-y-1.5 md:col-span-2">
              <span className="text-xs font-semibold text-charcoal-800">Dataset File (.csv, .xlsx, .xls · max 20 MB)</span>
              <input
                type="file"
                accept=".csv,.xlsx,.xls"
                onChange={(e) => setFile(e.target.files?.[0] || null)}
                className="block w-full rounded-xl border border-dashed border-sage-300 bg-ivory-50 px-4 py-2.5 text-sm file:mr-4 file:rounded-lg file:border-0 file:bg-forest-900 file:px-3 file:py-1.5 file:text-xs file:font-semibold file:text-limeaccent-400 hover:file:bg-forest-800"
              />
            </label>
            <Select label="Default Building (optional if in CSV)" value={building} onChange={(e) => setBuilding(e.target.value)}>
              <option value="">Use 'building' column</option>
              {buildings.map((b) => <option key={b.id} value={b.id}>{b.name}</option>)}
            </Select>
          </div>

          <div className="flex flex-wrap items-center justify-between gap-4">
            <label className="flex items-center gap-2 text-xs text-charcoal-800">
              <input type="checkbox" checked={isSynthetic} onChange={(e) => setIsSynthetic(e.target.checked)} className="rounded accent-forest-900" />
              Mark imported readings as synthetic/test data
            </label>
            <Button type="submit" variant="lime" disabled={uploading || !file}>
              <Upload className="w-4 h-4" /> {uploading ? "Validating & Importing..." : "Upload & Process"}
            </Button>
          </div>
        </form>
      </Card>

      {selectedImport && selectedImport.error_report.length > 0 && (
        <Card className="p-5 border-amber-300 bg-amber-50/50">
          <h3 className="font-display font-bold text-sm text-amber-900 mb-2">
            Validation Error Report — {selectedImport.file_name} ({selectedImport.failed_rows} rows)
          </h3>
          <ul className="space-y-1 text-xs text-amber-900 max-h-48 overflow-y-auto">
            {selectedImport.error_report.map((err, i) => (
              <li key={i}>Row {err.row}: {err.error}</li>
            ))}
          </ul>
        </Card>
      )}

      <Card className="overflow-x-auto">
        <div className="px-5 py-4 border-b border-sage-200 flex items-center gap-2">
          <FileSpreadsheet className="w-4 h-4 text-forest-700" />
          <h2 className="font-display font-bold text-base text-forest-900">Import History</h2>
        </div>
        <table className="w-full text-sm">
          <thead className="bg-ivory-50 text-left text-xs uppercase tracking-wider text-sage-500 border-b border-sage-200">
            <tr>
              <th className="px-4 py-3">File</th>
              <th className="px-4 py-3">Building</th>
              <th className="px-4 py-3">Status</th>
              <th className="px-4 py-3 text-right">Imported</th>
              <th className="px-4 py-3 text-right">Duplicates</th>
              <th className="px-4 py-3 text-right">Failed</th>
              <th className="px-4 py-3">Uploaded</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-sage-100">
            {imports.map((imp) => (
              <tr
                key={imp.id}
                onClick={() => setSelectedImport(imp)}
                className="hover:bg-ivory-50/70 cursor-pointer"
              >
                <td className="px-4 py-3">
                  <p className="font-medium text-forest-900">{imp.file_name}</p>
                  <div className="flex gap-1.5 mt-0.5">
                    <Badge variant="muted" className="text-[10px] py-0 uppercase">{imp.file_type}</Badge>
                    {imp.is_synthetic && <Badge variant="warning" className="text-[10px] py-0">Synthetic</Badge>}
                  </div>
                </td>
                <td className="px-4 py-3 text-xs text-sage-600">{imp.building_name || "Multi-building"}</td>
                <td className="px-4 py-3"><Badge variant={statusVariant(imp.status)}>{imp.status.replace(/_/g, " ")}</Badge></td>
                <td className="px-4 py-3 text-right font-semibold tabular-nums text-emerald-700">{imp.imported_rows}</td>
                <td className="px-4 py-3 text-right tabular-nums text-sage-600">{imp.duplicate_rows}</td>
                <td className="px-4 py-3 text-right tabular-nums text-red-600">{imp.failed_rows}</td>
                <td className="px-4 py-3 text-xs text-sage-500">{formatDateTime(imp.created_at)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>
    </div>
  );
};
