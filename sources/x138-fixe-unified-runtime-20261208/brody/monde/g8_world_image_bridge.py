"""Canonical G8 WORLD/IMAGE compatibility interface."""

from brody.adapters.g8_world_image_bridge import (
    evaluate_hypothesis_with_world_image,
    parse_and_evaluate_spatial_query,
    evaluate_multimodal_scene,
    OBSIDIA_BRODY,
    WORLD_IMAGE_REPO,
)

from brody.world import contextual_scene_graph_p165c as csg

from brody.adapters.g8_world_image_bridge import (
    WorldHypothesisSet,
    WorldMaterialRef,
    WorldStateHypothesis,
)
