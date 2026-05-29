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
```

## Repository Shape

- `configs/pipeline.json` defines the first conversion and evaluation passes.
- `scripts/mesh_metrics.py` reports mesh counts and bounding boxes for OBJ and PLY files.
- `meshes/` is ignored by default for generated mesh assets.

## License

MIT for code and project scaffolding. Meshes keep the license of their source captures.
