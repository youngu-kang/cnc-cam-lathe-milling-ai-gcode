import os
import json
import requests
from datetime import datetime, timezone

ACCESS_KEY = os.getenv("ONSHAPE_ACCESS_KEY", "YOUR_ACCESS_KEY_HERE")
SECRET_KEY = os.getenv("ONSHAPE_SECRET_KEY", "YOUR_SECRET_KEY_HERE")
BASE_URL = "https://cad.onshape.com/api/v6"

DOCUMENT_ID = "cd77405769069876e917b992"
WVM_TYPE = "w"
WVM_ID = "c85982646dfd77a74797dc62"
ELEMENT_ID = "a549d3d91812dee924e293bf"  # Verify this is your standalone APSD-LATHE Part Studio tab
PART_LABEL = "APSD-MILLING"


def onshape_get(endpoint: str, params: dict = None) -> dict:
    url = f"{BASE_URL}{endpoint}"
    resp = requests.get(
        url,
        auth=(ACCESS_KEY, SECRET_KEY),
        headers={"Accept": "application/json"},
        params=params or {},
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()


def parse_feature_parameters(feature: dict) -> dict:
    """Supports both flat Onshape REST v6 and legacy message-wrapped feature payloads."""
    f_body = feature.get("message", feature)
    extracted_params = {}
    for param in f_body.get("parameters", []):
        p_msg = param.get("message", param)
        param_id = p_msg.get("parameterId", "unknown")
        if "expression" in p_msg:
            extracted_params[param_id] = p_msg["expression"]
        elif "value" in p_msg:
            extracted_params[param_id] = p_msg["value"]
        elif "enumName" in p_msg:
            extracted_params[param_id] = f"{p_msg.get('enumName')}.{p_msg.get('value')}"
    return extracted_params


def build_cam_manifest() -> dict:
    parts_data = onshape_get(
        f"/parts/d/{DOCUMENT_ID}/{WVM_TYPE}/{WVM_ID}/e/{ELEMENT_ID}",
        params={"withThumbnails": "false"},
    )
    bbox_data = onshape_get(
        f"/partstudios/d/{DOCUMENT_ID}/{WVM_TYPE}/{WVM_ID}/e/{ELEMENT_ID}/boundingboxes"
    )
    mass_data = onshape_get(
        f"/partstudios/d/{DOCUMENT_ID}/{WVM_TYPE}/{WVM_ID}/e/{ELEMENT_ID}/massproperties"
    )
    features_data = onshape_get(
        f"/partstudios/d/{DOCUMENT_ID}/{WVM_TYPE}/{WVM_ID}/e/{ELEMENT_ID}/features"
    )

    # Overall Studio Bounding Box (mm)
    low_x, high_x = bbox_data.get("lowX", 0.0) * 1000.0, bbox_data.get("highX", 0.0) * 1000.0
    low_y, high_y = bbox_data.get("lowY", 0.0) * 1000.0, bbox_data.get("highY", 0.0) * 1000.0
    low_z, high_z = bbox_data.get("lowZ", 0.0) * 1000.0, bbox_data.get("highZ", 0.0) * 1000.0

    # Individual Bodies / Parts Metadata
    part_summaries = []
    bodies = mass_data.get("bodies", {})
    for p in parts_data:
        pid = p.get("partId")
        b_info = bodies.get(pid, {})
        vol_mm3 = (b_info.get("volume", [0.0])[0]) * 1e9 if b_info.get("volume") else 0.0
        area_mm2 = (b_info.get("area", [0.0])[0]) * 1e6 if b_info.get("area") else 0.0
        part_summaries.append({
            "part_id": pid,
            "name": p.get("name"),
            "body_type": p.get("bodyType"),
            "volume_mm3": round(vol_mm3, 2),
            "surface_area_mm2": round(area_mm2, 2),
        })

    # Parse Parametric Feature Tree (handles v6 flat keys)
    parsed_features = []
    for idx, feat in enumerate(features_data.get("features", []), start=1):
        f_body = feat.get("message", feat)
        parsed_features.append({
            "step_index": idx,
            "feature_name": f_body.get("name"),
            "feature_type": f_body.get("featureType"),
            "suppressed": f_body.get("suppressed", False),
            "parameters": parse_feature_parameters(f_body),
        })

    return {
        "schema_version": "1.1-CAM-ModeII",
        "part_identifier": PART_LABEL,
        "extraction_timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "source_reference": {
            "cad_system": "Onshape REST API v6",
            "document_id": DOCUMENT_ID,
            "wvm_type": WVM_TYPE,
            "wvm_id": WVM_ID,
            "element_id": ELEMENT_ID,
        },
        "units": "mm",
        "bounding_box_mm": {
            "x_min": round(low_x, 3),
            "x_max": round(high_x, 3),
            "y_min": round(low_y, 3),
            "y_max": round(high_y, 3),
            "z_min": round(low_z, 3),
            "z_max": round(high_z, 3),
            "delta_x": round(high_x - low_x, 3),
            "delta_y": round(high_y - low_y, 3),
            "delta_z": round(high_z - low_z, 3),
        },
        "parts_in_studio": part_summaries,
        "parametric_feature_tree": parsed_features,
    }


if __name__ == "__main__":
    manifest = build_cam_manifest()
    out_file = f"{PART_LABEL.lower().replace('-', '_')}_feature_manifest.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print(f"Saved {out_file}: {len(manifest['parts_in_studio'])} parts, {len(manifest['parametric_feature_tree'])} features.")