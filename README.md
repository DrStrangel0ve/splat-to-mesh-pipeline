# Splat To Mesh Pipeline

Pipelines for turning Gaussian splatting reconstructions into measurable mesh assets. The project is meant for workflows where splats are great for visualization, but downstream tools need geometry, collision, measurement, editing, or fabrication-ready surfaces.

## Workload

- Train or import a Gaussian splat scene.
- Convert splats into an intermediate density or surface representation.
- Extract a mesh with a reproducible method.
- Clean and simplify the mesh.
- Compare mesh quality against the original splat renderings and any available reference geometry.

## Candidate Methods

| Method | Role |
| --- | --- |
| SuGaR-style regularization | splat-aligned surface extraction |
| 2D Gaussian Splatting | surface-oriented reconstruction baseline |
| TSDF or depth fusion | geometry extraction from rendered depth |
| Poisson reconstruction | cleanup path for point-like exports |

## Quick Start

```bash
python scripts/mesh_metrics.py meshes/example.obj
python scripts/mesh_metrics.py meshes/*.ply --markdown
python scripts/ply_to_bbox_mesh.py --input-root exports --output-root meshes/bounding_boxes
```

## Populated Contents

This repo includes the open-video Gaussian `.ply` exports from the NCC full-frame experiment under `exports/`.

- `scripts/mesh_metrics.py` now reports bounding boxes for ASCII and binary little-endian PLY files.
- `scripts/ply_to_bbox_mesh.py` creates simple OBJ bounding-box proxy meshes from exported splat bounds.
- `meshes/bounding_boxes/` contains generated geometry sanity-check assets.
- `results/bbox_meshes.md` and `results/mesh_metrics.md` summarize the generated proxy meshes.

The bounding-box OBJs are not final surface reconstructions. They are deliberately small first-pass geometry artifacts that make it easy to confirm scale, extents, and downstream mesh handling before adding SuGaR, depth fusion, or Poisson reconstruction.

## Repository Shape

- `configs/pipeline.json` defines the first conversion and evaluation passes.
- `scripts/mesh_metrics.py` reports mesh counts and bounding boxes for OBJ and PLY files.
- `meshes/` is ignored by default for generated mesh assets.

## License

MIT for code and project scaffolding. Meshes keep the license of their source captures.
