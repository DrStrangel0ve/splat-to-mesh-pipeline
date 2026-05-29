# Project Plan

## Milestone 1: Mesh accounting

- Add basic mesh stats for OBJ and PLY outputs.
- Track vertices, faces, bounds, and file size.
- Keep mesh metrics next to the corresponding splat metrics.

## Milestone 2: Conversion baselines

- Add a depth-rendering path from Nerfstudio checkpoints.
- Add a depth-fusion or point-fusion mesh extraction baseline.
- Add a SuGaR or surface-oriented Gaussian baseline for object-centric scenes.

## Milestone 3: Quality evaluation

- Compare mesh renderings to held-out frames.
- Track Chamfer distance when reference geometry exists.
- Record simplification levels and visual artifacts.
- Publish side-by-side tables for splat quality and mesh usefulness.
