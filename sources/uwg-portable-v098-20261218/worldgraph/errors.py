class WorldGraphError(Exception): pass
class CapabilityError(WorldGraphError): pass
class AcquisitionDenied(WorldGraphError): pass
class AcquisitionError(WorldGraphError): pass
class HumanReviewRequired(WorldGraphError): pass
