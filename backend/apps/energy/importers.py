import io
import math
from datetime import timezone as dt_timezone

import pandas as pd
from django.db import transaction

from apps.buildings.models import Building, Floor, Zone
from apps.energy.models import DatasetImport, EnergyReading
from apps.equipment.models import Equipment


COLUMN_ALIASES = {
    "timestamp": ["timestamp", "datetime", "date_time", "time", "date", "reading_time"],
    "kwh": ["kwh", "consumption", "consumption_kwh", "energy_kwh", "energy", "usage_kwh"],
    "voltage": ["voltage", "voltage_v", "volts"],
    "current": ["current", "current_a", "amps", "amperes"],
    "power_kw": ["power_kw", "power", "active_power_kw", "kw"],
    "power_factor": ["power_factor", "pf"],
    "temperature_c": ["temperature_c", "temperature", "temp_c", "ambient_temp"],
    "operating_state": ["operating_state", "state", "equipment_state"],
    "building": ["building", "building_name"],
    "floor": ["floor", "floor_name"],
    "zone": ["zone", "zone_name"],
    "equipment": ["equipment", "equipment_name", "asset"],
}


def _normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    col_map = {}
    lower_cols = {str(c).strip().lower().replace(" ", "_"): c for c in df.columns}
    for canonical, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            if alias in lower_cols:
                col_map[lower_cols[alias]] = canonical
                break
    return df.rename(columns=col_map)


def _safe_float(val):
    if val is None or (isinstance(val, float) and math.isnan(val)):
        return None
    try:
        s = str(val).strip()
        if s == "" or s.lower() in ("nan", "none", "null"):
            return None
        f = float(s)
        return None if math.isnan(f) or math.isinf(f) else f
    except Exception:
        return None


def process_energy_import(
    dataset_import: DatasetImport,
    file_bytes: bytes,
    default_building: Building | None = None,
    is_synthetic: bool = False,
) -> DatasetImport:
    dataset_import.status = "processing"
    dataset_import.save(update_fields=["status"])

    filename = dataset_import.file_name.lower()
    errors = []

    try:
        if filename.endswith(".csv"):
            df = pd.read_csv(io.BytesIO(file_bytes))
            dataset_import.file_type = "csv"
        elif filename.endswith(".xlsx") or filename.endswith(".xls"):
            df = pd.read_excel(io.BytesIO(file_bytes))
            dataset_import.file_type = "xlsx" if filename.endswith(".xlsx") else "xls"
        else:
            raise ValueError("Unsupported file format. Please upload a CSV or Excel (.xlsx/.xls) file.")
    except Exception as exc:
        dataset_import.status = "failed"
        dataset_import.error_report = [{"row": 0, "error": f"Unable to parse file: {exc}"}]
        dataset_import.save()
        return dataset_import

    df = _normalize_columns(df)
    if "timestamp" not in df.columns or "kwh" not in df.columns:
        dataset_import.status = "failed"
        dataset_import.error_report = [
            {
                "row": 0,
                "error": "Required columns 'timestamp' and 'kwh' were not found. "
                f"Detected columns: {', '.join(map(str, df.columns))}",
            }
        ]
        dataset_import.save()
        return dataset_import

    org = dataset_import.organization
    buildings_by_name = {
        b.name.strip().lower(): b for b in Building.objects.filter(organization=org)
    }
    floors_by_key = {
        (f.building_id, f.name.strip().lower()): f
        for f in Floor.objects.filter(building__organization=org)
    }
    zones_by_key = {
        (z.floor.building_id, z.name.strip().lower()): z
        for z in Zone.objects.select_related("floor").filter(floor__building__organization=org)
    }
    equipment_by_key = {
        (e.building_id, e.name.strip().lower()): e
        for e in Equipment.objects.filter(building__organization=org)
    }

    # Existing timestamps cache for duplicate detection per (building, zone, equipment)
    existing_keys = set(
        EnergyReading.objects.filter(building__organization=org).values_list(
            "building_id", "zone_id", "equipment_id", "timestamp"
        )
    )
    seen_in_file = set()

    to_create = []
    duplicate_count = 0
    total_rows = len(df)

    for idx, row in df.iterrows():
        row_num = int(idx) + 2  # 1-indexed header + row
        try:
            ts_raw = row.get("timestamp")
            ts = pd.to_datetime(ts_raw, errors="coerce", utc=True)
            if pd.isna(ts):
                errors.append({"row": row_num, "error": f"Invalid timestamp: {ts_raw!r}"})
                continue
            ts_py = ts.to_pydatetime().astimezone(dt_timezone.utc)

            kwh = _safe_float(row.get("kwh"))
            if kwh is None:
                errors.append({"row": row_num, "error": "Missing or invalid numeric 'kwh' value."})
                continue
            if kwh < 0 or kwh > 1_000_000:
                errors.append({"row": row_num, "error": f"Out-of-range 'kwh' value: {kwh}"})
                continue

            building = default_building
            if "building" in df.columns and pd.notna(row.get("building")):
                b_name = str(row.get("building")).strip().lower()
                if b_name in buildings_by_name:
                    building = buildings_by_name[b_name]
                elif building is None:
                    errors.append({"row": row_num, "error": f"Unknown building: {row.get('building')!r}"})
                    continue
            if building is None:
                errors.append({"row": row_num, "error": "No building specified for this row."})
                continue

            floor = None
            if "floor" in df.columns and pd.notna(row.get("floor")):
                floor = floors_by_key.get((building.id, str(row.get("floor")).strip().lower()))

            zone = None
            if "zone" in df.columns and pd.notna(row.get("zone")):
                zone = zones_by_key.get((building.id, str(row.get("zone")).strip().lower()))
                if zone and not floor:
                    floor = zone.floor

            equipment = None
            if "equipment" in df.columns and pd.notna(row.get("equipment")):
                equipment = equipment_by_key.get((building.id, str(row.get("equipment")).strip().lower()))
                if equipment:
                    floor = floor or equipment.floor
                    zone = zone or equipment.zone

            dedup_key = (building.id, zone.id if zone else None, equipment.id if equipment else None, ts_py)
            if dedup_key in existing_keys or dedup_key in seen_in_file:
                duplicate_count += 1
                continue
            seen_in_file.add(dedup_key)

            op_state = ""
            if "operating_state" in df.columns and pd.notna(row.get("operating_state")):
                op_state = str(row.get("operating_state")).strip().lower()[:20]

            to_create.append(
                EnergyReading(
                    building=building,
                    floor=floor,
                    zone=zone,
                    equipment=equipment,
                    dataset_import=dataset_import,
                    timestamp=ts_py,
                    kwh=round(kwh, 4),
                    voltage=_safe_float(row.get("voltage")),
                    current=_safe_float(row.get("current")),
                    power_kw=_safe_float(row.get("power_kw")),
                    power_factor=_safe_float(row.get("power_factor")),
                    temperature_c=_safe_float(row.get("temperature_c")),
                    operating_state=op_state,
                    source="synthetic" if is_synthetic else "csv_import",
                    is_synthetic=is_synthetic,
                )
            )
        except Exception as exc:
            errors.append({"row": row_num, "error": str(exc)})

    with transaction.atomic():
        if to_create:
            EnergyReading.objects.bulk_create(to_create, batch_size=1000)

    dataset_import.total_rows = total_rows
    dataset_import.imported_rows = len(to_create)
    dataset_import.duplicate_rows = duplicate_count
    dataset_import.failed_rows = len(errors)
    dataset_import.error_report = errors[:200]
    dataset_import.is_synthetic = is_synthetic

    if len(to_create) == 0 and len(errors) > 0:
        dataset_import.status = "failed"
    elif len(errors) > 0:
        dataset_import.status = "completed_with_errors"
    else:
        dataset_import.status = "completed"
    dataset_import.save()
    return dataset_import
