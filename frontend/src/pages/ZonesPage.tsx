import React, { useEffect, useState } from "react";
import { Layers, Plus } from "lucide-react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api, extractApiError } from "@/services/api";
import { useAuth } from "@/hooks/useAuth";
import { useToast } from "@/hooks/useToast";
import { Building, Floor, Room, Zone } from "@/types";
import { formatKwh } from "@/utils/format";
import { Badge, Button, Card, Input, Modal, PageHeader, Select } from "@/components/ui";
import { CHART_COLORS } from "@/charts/theme";

export const ZonesPage: React.FC = () => {
  const { hasRole } = useAuth();
  const canWrite = hasRole("super_admin", "org_admin", "facility_manager");
  const toast = useToast();

  const [buildings, setBuildings] = useState<Building[]>([]);
  const [floors, setFloors] = useState<Floor[]>([]);
  const [zones, setZones] = useState<Zone[]>([]);
  const [rooms, setRooms] = useState<Room[]>([]);
  const [buildingFilter, setBuildingFilter] = useState("");
  const [modal, setModal] = useState<"floor" | "zone" | "room" | null>(null);

  const [floorForm, setFloorForm] = useState({ building: "", name: "", floor_number: "1", area_sqm: "500" });
  const [zoneForm, setZoneForm] = useState({ floor: "", name: "", zone_type: "Office", area_sqm: "200", monthly_target_kwh: "" });
  const [roomForm, setRoomForm] = useState({ zone: "", name: "", room_number: "", occupancy_capacity: "12" });

  const load = async () => {
    try {
      const [b, f, z, r] = await Promise.all([
        api.get("/buildings/?page_size=100"),
        api.get("/floors/?page_size=100"),
        api.get("/zones/?page_size=100"),
        api.get("/rooms/?page_size=100"),
      ]);
      setBuildings(b.data.results || []);
      setFloors(f.data.results || []);
      setZones(z.data.results || []);
      setRooms(r.data.results || []);
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  useEffect(() => {
    load();
  }, []);

  const filteredFloors = buildingFilter ? floors.filter((f) => String(f.building) === buildingFilter) : floors;
  const filteredZones = buildingFilter ? zones.filter((z) => String(z.building_id) === buildingFilter) : zones;

  const submitFloor = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post("/floors/", { ...floorForm, building: Number(floorForm.building), floor_number: Number(floorForm.floor_number), area_sqm: Number(floorForm.area_sqm) });
      toast.push("Floor added.", "success");
      setModal(null);
      load();
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  const submitZone = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post("/zones/", {
        ...zoneForm,
        floor: Number(zoneForm.floor),
        area_sqm: Number(zoneForm.area_sqm),
        monthly_target_kwh: zoneForm.monthly_target_kwh ? Number(zoneForm.monthly_target_kwh) : null,
      });
      toast.push("Zone added.", "success");
      setModal(null);
      load();
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  const submitRoom = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post("/rooms/", { ...roomForm, zone: Number(roomForm.zone), occupancy_capacity: Number(roomForm.occupancy_capacity) });
      toast.push("Room assigned to zone.", "success");
      setModal(null);
      load();
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Floors, Zones & Rooms"
        subtitle="Organize spaces within buildings, compare energy usage across zones, and identify high-consumption areas."
        actions={
          canWrite ? (
            <>
              <Button variant="secondary" onClick={() => { setFloorForm({ ...floorForm, building: String(buildings[0]?.id || "") }); setModal("floor"); }}>
                <Plus className="w-4 h-4" /> Floor
              </Button>
              <Button variant="secondary" onClick={() => { setZoneForm({ ...zoneForm, floor: String(floors[0]?.id || "") }); setModal("zone"); }}>
                <Plus className="w-4 h-4" /> Zone
              </Button>
              <Button variant="lime" onClick={() => { setRoomForm({ ...roomForm, zone: String(zones[0]?.id || "") }); setModal("room"); }}>
                <Plus className="w-4 h-4" /> Room
              </Button>
            </>
          ) : null
        }
      />

      <Card className="p-4 max-w-xs">
        <Select label="Filter by Building" value={buildingFilter} onChange={(e) => setBuildingFilter(e.target.value)}>
          <option value="">All Buildings</option>
          {buildings.map((b) => <option key={b.id} value={b.id}>{b.name}</option>)}
        </Select>
      </Card>

      {/* Zone Comparison Chart */}
      <Card className="p-5">
        <h2 className="font-display font-bold text-lg text-forest-900 mb-1">Zone Energy Comparison</h2>
        <p className="text-xs text-sage-500 mb-4">Total kWh recorded per zone across selected building(s)</p>
        <div className="h-64 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={filteredZones}>
              <CartesianGrid strokeDasharray="3 3" stroke={CHART_COLORS.grid} />
              <XAxis dataKey="name" tick={{ fontSize: 11, fill: CHART_COLORS.sage }} tickLine={false} />
              <YAxis tick={{ fontSize: 11, fill: CHART_COLORS.sage }} tickLine={false} width={52} />
              <Tooltip formatter={(v: number) => formatKwh(v)} />
              <Bar dataKey="total_kwh" name="Total kWh" fill={CHART_COLORS.pine} radius={[8, 8, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </Card>

      {/* Tables */}
      <div className="grid lg:grid-cols-2 gap-5">
        <Card className="p-5 overflow-x-auto">
          <h3 className="font-display font-bold text-base text-forest-900 mb-3 flex items-center gap-2">
            <Layers className="w-4 h-4 text-forest-700" /> Floors ({filteredFloors.length})
          </h3>
          <table className="w-full text-sm">
            <thead className="text-left text-xs text-sage-500 border-b border-sage-200">
              <tr>
                <th className="py-2 pr-3">Building</th>
                <th className="py-2 pr-3">Floor</th>
                <th className="py-2 pr-3 text-right">Zones</th>
                <th className="py-2 text-right">Total kWh</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-sage-100">
              {filteredFloors.map((f) => (
                <tr key={f.id}>
                  <td className="py-2.5 pr-3 text-sage-600">{f.building_name}</td>
                  <td className="py-2.5 pr-3 font-medium text-forest-900">{f.name}</td>
                  <td className="py-2.5 pr-3 text-right tabular-nums">{f.zone_count}</td>
                  <td className="py-2.5 text-right font-semibold tabular-nums text-forest-900">{formatKwh(f.total_kwh)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>

        <Card className="p-5 overflow-x-auto">
          <h3 className="font-display font-bold text-base text-forest-900 mb-3">Zones ({filteredZones.length}) & Rooms ({rooms.length})</h3>
          <table className="w-full text-sm">
            <thead className="text-left text-xs text-sage-500 border-b border-sage-200">
              <tr>
                <th className="py-2 pr-3">Zone</th>
                <th className="py-2 pr-3">Type</th>
                <th className="py-2 pr-3 text-right">Rooms</th>
                <th className="py-2 text-right">kWh</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-sage-100">
              {filteredZones.map((z) => (
                <tr key={z.id}>
                  <td className="py-2.5 pr-3">
                    <p className="font-medium text-forest-900">{z.name}</p>
                    <p className="text-[11px] text-sage-500">{z.building_name} · {z.floor_name}</p>
                  </td>
                  <td className="py-2.5 pr-3"><Badge variant="muted">{z.zone_type}</Badge></td>
                  <td className="py-2.5 pr-3 text-right tabular-nums">{z.room_count}</td>
                  <td className="py-2.5 text-right font-semibold tabular-nums text-forest-900">{formatKwh(z.total_kwh)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
      </div>

      <Modal open={modal === "floor"} title="Add Floor" onClose={() => setModal(null)}>
        <form onSubmit={submitFloor} className="space-y-4">
          <Select label="Building" required value={floorForm.building} onChange={(e) => setFloorForm({ ...floorForm, building: e.target.value })}>
            {buildings.map((b) => <option key={b.id} value={b.id}>{b.name}</option>)}
          </Select>
          <Input label="Floor Name" required placeholder="Floor 4 - Labs" value={floorForm.name} onChange={(e) => setFloorForm({ ...floorForm, name: e.target.value })} />
          <div className="grid grid-cols-2 gap-3">
            <Input label="Floor Number" type="number" required value={floorForm.floor_number} onChange={(e) => setFloorForm({ ...floorForm, floor_number: e.target.value })} />
            <Input label="Area (m²)" type="number" required value={floorForm.area_sqm} onChange={(e) => setFloorForm({ ...floorForm, area_sqm: e.target.value })} />
          </div>
          <div className="flex justify-end gap-2">
            <Button type="button" variant="secondary" onClick={() => setModal(null)}>Cancel</Button>
            <Button type="submit" variant="lime">Create Floor</Button>
          </div>
        </form>
      </Modal>

      <Modal open={modal === "zone"} title="Add Zone" onClose={() => setModal(null)}>
        <form onSubmit={submitZone} className="space-y-4">
          <Select label="Floor" required value={zoneForm.floor} onChange={(e) => setZoneForm({ ...zoneForm, floor: e.target.value })}>
            {floors.map((f) => <option key={f.id} value={f.id}>{f.building_name} · {f.name}</option>)}
          </Select>
          <Input label="Zone Name" required value={zoneForm.name} onChange={(e) => setZoneForm({ ...zoneForm, name: e.target.value })} />
          <div className="grid grid-cols-2 gap-3">
            <Input label="Zone Type" value={zoneForm.zone_type} onChange={(e) => setZoneForm({ ...zoneForm, zone_type: e.target.value })} />
            <Input label="Target kWh (optional)" type="number" value={zoneForm.monthly_target_kwh} onChange={(e) => setZoneForm({ ...zoneForm, monthly_target_kwh: e.target.value })} />
          </div>
          <div className="flex justify-end gap-2">
            <Button type="button" variant="secondary" onClick={() => setModal(null)}>Cancel</Button>
            <Button type="submit" variant="lime">Create Zone</Button>
          </div>
        </form>
      </Modal>

      <Modal open={modal === "room"} title="Assign Room to Zone" onClose={() => setModal(null)}>
        <form onSubmit={submitRoom} className="space-y-4">
          <Select label="Zone" required value={roomForm.zone} onChange={(e) => setRoomForm({ ...roomForm, zone: e.target.value })}>
            {zones.map((z) => <option key={z.id} value={z.id}>{z.building_name} · {z.name}</option>)}
          </Select>
          <Input label="Room Name" required value={roomForm.name} onChange={(e) => setRoomForm({ ...roomForm, name: e.target.value })} />
          <div className="grid grid-cols-2 gap-3">
            <Input label="Room Number" value={roomForm.room_number} onChange={(e) => setRoomForm({ ...roomForm, room_number: e.target.value })} />
            <Input label="Capacity" type="number" value={roomForm.occupancy_capacity} onChange={(e) => setRoomForm({ ...roomForm, occupancy_capacity: e.target.value })} />
          </div>
          <div className="flex justify-end gap-2">
            <Button type="button" variant="secondary" onClick={() => setModal(null)}>Cancel</Button>
            <Button type="submit" variant="lime">Create Room</Button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
