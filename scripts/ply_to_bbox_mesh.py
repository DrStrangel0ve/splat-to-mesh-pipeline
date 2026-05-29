#!/usr/bin/env python3
"""Convert Gaussian PLY bounds into simple OBJ bounding-box proxy meshes."""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path
from typing import Any


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-root", type=Path, default=Path("exports"))
    parser.add_argument("--output-root", type=Path, default=Path("meshes/bounding_boxes"))
    parser.add_argument("--summary", type=Path, default=Path("results/bbox_meshes.md"))
    return parser.parse_args()


def mesh_metrics(path: Path) -> dict[str, Any]:
    completed = subprocess.run(
        ["python", "scripts/mesh_metrics.py", str(path)],
        check=True,
        capture_output=True,
        text=True,
    )
    rows = json.loads(completed.stdout)
    return rows[0]


def write_bbox_obj(bounds: list[list[float]], destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    lo, hi = bounds
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    vertices = [
        (x0, y0, z0),
        (x1, y0, z0),
        (x1, y1, z0),
        (x0, y1, z0),
        (x0, y0, z1),
        (x1, y0, z1),
        (x1, y1, z1),
        (x0, y1, z1),
    ]
    faces = [
        (1, 2, 3, 4),
        (5, 8, 7, 6),
        (1, 5, 6, 2),
        (2, 6, 7, 3),
        (3, 7, 8, 4),
        (4, 8, 5, 1),
    ]
    lines = ["# Bounding-box proxy mesh generated from Gaussian PLY coordinates"]
    lines.extend(f"v {x:.8f} {y:.8f} {z:.8f}" for x, y, z in vertices)
    lines.extend("f " + " ".join(str(index) for index in face) for face in faces)
    destination.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_summary(rows: list[dict[str, Any]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Bounding-Box Proxy Meshes",
        "",
        "These are not final surface reconstructions. They are geometry sanity-check assets generated from the spatial extent of each exported Gaussian PLY.",
        "",
        "| Source PLY | Proxy OBJ | Vertices | BBox |",
        "| --- | --- | ---: | --- |",
    ]
    for row in rows:
        lines.append(f"| `{row['source']}` | `{row['mesh']}` | {row['source_vertices']} | `{json.dumps(row['bbox'])}` |")
    lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    args = parse_args()
    rows: list[dict[str, Any]] = []
    for source in sorted(args.input_root.glob("**/*.ply")):
        stats = mesh_metrics(source)
        bounds = stats.get("bbox")
        if not bounds:
            continue
        relative = source.relative_to(args.input_root)
        destination = (args.output_root / relative).with_suffix(".obj")
        write_bbox_obj(bounds, destination)
        rows.append(
            {
                "source": str(source),
                "mesh": str(destination),
                "source_vertices": stats["vertices"],
                "bbox": bounds,
            }
        )
    write_summary(rows, args.summary)
    print(json.dumps({"meshes": len(rows), "summary": str(args.summary)}, indent=2))


if __name__ == "__main__":
    main()
