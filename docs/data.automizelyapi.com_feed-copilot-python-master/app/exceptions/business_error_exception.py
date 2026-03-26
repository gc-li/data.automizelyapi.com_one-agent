# !/usr/bin/env python
# encoding: utf-8
"""
@Author: xs.wu
@File: business_error_exception.py
@Time: 2023/04/03
@Desc: 业务异常
"""
from constants.business_code import (
    BUSINESS_40000_INVALID_JSON_PAYLOAD,
    BUSINESS_40300_FEATURE_NOT_ENABLED,
    BUSINESS_40400_NOT_FOUND,
    BUSINESS_42210_MISSING_PARAMETERS,
    BUSINESS_42220_INVALID_PARAMETERS,
    BUSINESS_42230_MISSING_HEADERS,
    BUSINESS_42240_INVALID_HEADERS,
)
from starlette.status import (
    HTTP_400_BAD_REQUEST,
    HTTP_403_FORBIDDEN,
    HTTP_404_NOT_FOUND,
    HTTP_422_UNPROCESSABLE_ENTITY,
)


class BusinessErrorException(Exception):
    def __init__(self, status_code: int, meta_code: int, field: str = None, detail: str = None) -> None:
        """Business error exception.

        Args:
            status_code (int): The HTTP status code.
            meta_code (int): The business error code.
            field (str, optional): The parameter name. Defaults to None.
            detail (str, optional): The error message. Defaults to None.

        Raises:
            BusinessErrorException: The business error exception.
        """

        self.status_code = status_code
        self.meta_code = meta_code
        self.field = field
        self.detail = detail

    def __str__(self) -> str:
        class_name = self.__class__.__name__

        return (
            f"{class_name}(status_code={self.status_code!r}, meta_code={self.meta_code!r}, "
            f"field={self.field!r}, detail={self.detail!r})"
        )


class MissingParameterException(BusinessErrorException):
    def __init__(self, field: str):
        """Missing parameter exception.

        Args:
            field (str): The parameter name.

        Raises:
            MissingParameterException: The parameter is missing.
        """

        status_code = HTTP_422_UNPROCESSABLE_ENTITY
        meta_code = BUSINESS_42210_MISSING_PARAMETERS
        detail = "The parameter {} is missing.".format(field)
        super().__init__(status_code, meta_code, field, detail)


class InvalidParameterException(BusinessErrorException):
    def __init__(self, field: str):
        """Invalid parameter exception.

        Args:
            field (str): The parameter name.

        Raises:
            InvalidParameterException: The parameter is invalid.
        """

        status_code = HTTP_422_UNPROCESSABLE_ENTITY
        meta_code = BUSINESS_42220_INVALID_PARAMETERS
        detail = "The parameter {} is invalid.".format(field)
        super().__init__(status_code, meta_code, field, detail)


class InvalidJsonPayloadException(BusinessErrorException):
    def __init__(self):
        """Invalid JSON payload exception.

        Raises:
            InvalidJsonPayloadException: The payload is not valid JSON.
        """

        status_code = HTTP_400_BAD_REQUEST
        meta_code = BUSINESS_40000_INVALID_JSON_PAYLOAD
        detail = "The payload is not valid JSON."
        super().__init__(status_code, meta_code, detail)


class MissingHeaderException(BusinessErrorException):
    def __init__(self, field: str):
        """Missing header exception.

        Args:
            field (str): The header name.

        Raises:
            MissingHeaderException: The header is missing.
        """

        status_code = HTTP_422_UNPROCESSABLE_ENTITY
        meta_code = BUSINESS_42230_MISSING_HEADERS
        detail = "The header {} is missing.".format(field)
        super().__init__(status_code, meta_code, field, detail)


class InvalidHeaderException(BusinessErrorException):
    def __init__(self, field: str):
        """Invalid header exception.

        Args:
            field (str): The header name.

        Raises:
            InvalidHeaderException: The header is invalid.
        """

        status_code = HTTP_422_UNPROCESSABLE_ENTITY
        meta_code = BUSINESS_42240_INVALID_HEADERS
        detail = "The header {} is invalid.".format(field)
        super().__init__(status_code, meta_code, field, detail)


class FeatureNotEnabledException(BusinessErrorException):
    def __init__(self, feature_code: str):
        """Feature not enabled exception.

        Args:
            feature_code (str): The feature code.

        Raises:
            FeatureNotEnabledException: The feature is not enabled.
        """

        status_code = HTTP_403_FORBIDDEN
        meta_code = BUSINESS_40300_FEATURE_NOT_ENABLED
        detail = "The feature {} is not enabled for this organization.".format(feature_code)
        super().__init__(status_code, meta_code, feature_code, detail)


class NotFoundException(BusinessErrorException):
    def __init__(self, resource: str, resource_id: str = None):
        """Not found exception.

        Args:
            resource (str): The resource type (e.g., "session", "user").
            resource_id (str, optional): The resource identifier. Defaults to None.

        Raises:
            NotFoundException: The resource is not found.
        """

        status_code = HTTP_404_NOT_FOUND
        meta_code = BUSINESS_40400_NOT_FOUND
        if resource_id:
            detail = "The {} with id '{}' was not found.".format(resource, resource_id)
            field = resource_id
        else:
            detail = "The {} was not found.".format(resource)
            field = resource
        super().__init__(status_code, meta_code, field, detail)
