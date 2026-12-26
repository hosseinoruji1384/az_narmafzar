class RealEstateException(Exception):
    """Base domain exception for real estate operations."""
    pass

class ValidationError(RealEstateException):
    pass

class PropertyUnavailableError(RealEstateException):
    pass

class OfferBelowReserveError(RealEstateException):
    pass

class ViewingCollisionError(RealEstateException):
    pass

class InvalidContractStateError(RealEstateException):
    pass
