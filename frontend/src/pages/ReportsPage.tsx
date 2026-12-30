import React, { useEffect, useState } from "react";
import { Download, FileBarChart2, Plus } from "lucide-react";
import { api, extractApiError } from "@/services/api";
import { useToast } from "@/hooks/useToast";
import { Building, EnergyReport } from "@/types";
import { downloadBlob, formatDateTime } from "@/utils/format";
import { Badge, Button, Card, Input, PageHeader, Select } from "@/components/ui";

const REPORT_TYPES = [
  ["daily", "Daily Energy Report"],
  ["weekly", "Weekly Energy Report"],
  ["monthly", "Monthly Consumption Report"],
  ["building_comparison", "Building Comparison Report"],
  ["anomaly", "Anomaly Detection Report"],
  ["waste", "Energy Wastage Report"],
  ["cost", "Cost Analysis Report"],
  ["recommendation", "Energy-Saving Recommendation Report"],
];

export const ReportsPage: React.FC = () => {
  const toast = useToast();
  const [reports, setReports] = useState<EnergyReport[]>([]);
  const [buildings, setBuildings] = useState<Building[]>([]);
  const [form, setForm] = useState({ title: "", report_type: "monthly", file_format: "pdf", building: "" });
  const [generating, setGenerating] = useState(false);

  const load = async () => {
    try {
      const [rRes, bRes] = await Promise.all([
        api.get("/reports/?page_size=50"),
        api.get("/buildings/?page_size=100"),
      ]);
      setReports(rRes.data.results || []);
      setBuildings(bRes.data.results || []);
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  useEffect(() => {
    load();
  }, []);

  const generate = async (e: React.FormEvent) => {
    e.preventDefault();
    setGenerating(true);
    try {
      const { data } = await api.post<EnergyReport>("/reports/generate/", {
        ...form,
        building: form.building ? Number(form.building) : null,
      });
      toast.push(`${data.file_format.toUpperCase()} report generated successfully.`, "success");
      setForm({ ...form, title: "" });
      load();
    } catch (err) {
      toast.push(extractApiError(err, "Report generation failed."), "error");
    } finally {
      setGenerating(false);
    }
  };

  const download = async (r: EnergyReport) => {
    try {
      const { data } = await api.get(`/reports/${r.id}/download/`, { responseType: "blob" });
      downloadBlob(data, `wattwise_${r.report_type}_${r.id}.${r.file_format}`);
    } catch (err) {
      toast.push(extractApiError(err, "Download failed."), "error");
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Reports & Exports"
        subtitle="Generate downloadable PDF (with embedded charts), CSV, and Excel energy reports backed by live database aggregations."
      />

      <Card className="p-6">
        <form onSubmit={generate} className="grid sm:grid-cols-2 lg:grid-cols-5 gap-3 items-end">
          <Input label="Report Title (optional)" placeholder="Q4 Executive Summary" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} />
          <Select label="Report Type" value={form.report_type} onChange={(e) => setForm({ ...form, report_type: e.target.value })}>
            {REPORT_TYPES.map(([val, label]) => <option key={val} value={val}>{label}</option>)}
          </Select>
          <Select label="Scope" value={form.building} onChange={(e) => setForm({ ...form, building: e.target.value })}>
            <option value="">All Buildings</option>
            {buildings.map((b) => <option key={b.id} value={b.id}>{b.name}</option>)}
          </Select>
          <Select label="Format" value={form.file_format} onChange={(e) => setForm({ ...form, file_format: e.target.value })}>
            <option value="pdf">PDF (with chart)</option>
            <option value="csv">CSV</option>
            <option value="xlsx">Excel (XLSX)</option>
          </Select>
          <Button type="submit" variant="lime" disabled={generating}>
            <Plus className="w-4 h-4" /> {generating ? "Generating..." : "Generate"}
          </Button>
        </form>
      </Card>

      <Card className="overflow-x-auto">
        <div className="px-5 py-4 border-b border-sage-200 flex items-center gap-2">
          <FileBarChart2 className="w-4 h-4 text-forest-700" />
          <h2 className="font-display font-bold text-base text-forest-900">Generated Reports ({reports.length})</h2>
        </div>
        <table className="w-full text-sm">
          <thead className="bg-ivory-50 text-left text-xs uppercase tracking-wider text-sage-500 border-b border-sage-200">
            <tr>
              <th className="px-4 py-3">Title</th>
              <th className="px-4 py-3">Type</th>
              <th className="px-4 py-3">Scope</th>
              <th className="px-4 py-3">Format</th>
              <th className="px-4 py-3">Generated</th>
              <th className="px-4 py-3 text-right">Download</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-sage-100">
            {reports.map((r) => (
              <tr key={r.id} className="hover:bg-ivory-50/60">
                <td className="px-4 py-3 font-medium text-forest-900">{r.title}</td>
                <td className="px-4 py-3 text-xs text-sage-600">{r.report_type_label}</td>
                <td className="px-4 py-3 text-xs text-sage-600">{r.building_name}</td>
                <td className="px-4 py-3"><Badge variant="dark" className="uppercase">{r.file_format}</Badge></td>
                <td className="px-4 py-3 text-xs text-sage-500">{formatDateTime(r.created_at)}</td>
                <td className="px-4 py-3 text-right">
                  <Button variant="secondary" size="sm" onClick={() => download(r)}>
                    <Download className="w-3.5 h-3.5" /> Download
                  </Button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>
    </div>
  );
};
