# Perspective transformation V0.12

**Status: IMPLEMENTED for explicit field projection; PARTIAL for general perspective changes.**

`PerspectiveTransformation` accepts only `field_projection` or `human_defined_mapping`; it preserves source ID, mapping, conditions, invariants, differences, information loss, reversibility and provenance. No coordinate conversion or mathematical transformation is invented. Discovery activates selected angle/scale/representation dimensions, but it does not autonomously derive valid transformations for arbitrary domain representations.
