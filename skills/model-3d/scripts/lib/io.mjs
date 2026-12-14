import { NodeIO, VertexLayout } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';

// Register every known extension so material extras (specular, emissive strength…) survive a rewrite.
// Write one buffer view per attribute, like the games' own GLBs: game code that copies
// `attribute.array` (geometry merging) overflows on interleaved buffers ("offset is out of bounds").
export const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).setVertexLayout(VertexLayout.SEPARATE);
