"""NECROZMA status codes, used to handle different outcomes.

This module contains both the functions for custom status codes and custom
exceptions. We devise a hybrid approach, allowing both.
"""

import datetime

# isort: split
import sparroworcinus_necrozma as necrozma
from sparroworcinus_necrozma.library import hint

# isort: split


class NecrozmaStatus(Exception):
    """Blank template parent for status code classes and exceptions."""

    # User provided values...
    user_message: str | None = None
    user_code: int | None = None
    # Defaults...
    default_message: str = "Message not set for this template code."
    default_code: int | None = 999

    # Internal values...
    _datetime: hint.datetime | None = None

    def __init__(
        self: hint.Self, message: str | None = None, code: int | None = None
    ) -> None:
        """Initialize the status class.

        Parameters
        ----------
        message : str, default = None
            The message of this status class. If None, a default message will
            be used.
        code : int, default = None
            The code of this status class. If None, a default code will be used.

        Return
        ------
        None
        """
        # Applying the parameters as provided, or the defaults otherwise.
        self.user_message = message
        self.user_code = code

        # Storing the datetime of this instance, which is used for printing.
        self._datetime = datetime.datetime.now()

        # Instantiating the super class.
        super().__init__(self.message)

    def __bool__(self: hint.Self) -> bool:
        """Return the boolean value of the status class.

        The boolean value of the status class is derived from the code value
        of the status code class. By convention, any status code 10 or above
        is considered a failure (False).

        Parameters
        ----------
        None

        Returns
        -------
        boolean : bool
            The boolean value of the status class. Generally, True for
            success and False for failure.
        """
        status_code_partition = 10
        return self.code < status_code_partition

    def __str__(self: hint.Self) -> str:
        """Return the string representation of the status class.

        Parameters
        ----------
        None

        Returns
        -------
        string : str
            The string representation of the status class; which by default
            is a formatted version of the message.
        """
        time_string = self._datetime.strftime("%Y-%m-%d %H:%M:%S")
        type_string = type(self).__name__
        message_string = self.message
        return f"[{time_string}] {type_string}: {message_string}"

    @property
    def name(self: hint.Self) -> str:
        """Return the name of the status class.

        Parameters
        ----------
        None

        Returns
        -------
        name : str
            The name of the status class.
        """
        return str(self.__class__.__name__)

    @property
    def message(self: hint.Self) -> str:
        """Return the message of the status class.

        Parameters
        ----------
        None

        Returns
        -------
        message : str
            The message of the status class.
        """
        # We provide the user message if they provided one.
        if self.user_message is not None:
            message = self.user_message
        else:
            message = self.default_message
        return message

    @property
    def code(self: hint.Self) -> int:
        """Return the code of the status class.

        Parameters
        ----------
        None

        Returns
        -------
        code : int
            The code of the status class.
        """
        # We provide the user code if they provided one.
        if self.user_code is not None:
            code = self.user_code
        else:
            code = self.default_code
        return code


class Success(NecrozmaStatus):
    """A successful operation."""

    default_message: str = "Operation completed successfully"
    default_code: int = 0


class Failure(NecrozmaStatus):
    """A failed operation."""

    default_message: str = "Operation failed."
    default_code: int = 10


class NoEntryFailure(Failure):
    """No entry was found for a query, search, or lookup otherwise."""

    default_message: str = "No entry was found for the query or search."
    default_code: int = 11


class ExceptionReturnFailure(Failure):
    """An exception was raised during the operation, and this is a return.

    This failure is a little special, and should only be used as the
    return object for a function where an exception was raise. However,
    conventionally, as an exception has already been raised, this Failure
    object should do nothing but work as a filler for unreachable return code.
    """

    default_message: str = "An exception was raised during the operation."
    default_code: int = 99


class BaseError(Failure):
    """An error occurred during the operation.

    This class is special as it serves to be the inheritance parent for all
    custom exceptions in NECROZMA. allowing for the catching of all of these
    custom exceptions if needed.
    """

    default_message: str = "An error occurred during the operation."
    default_code: int = 100


class InputError(BaseError):
    """An error occurred due to invalid input."""

    default_message: str = "An error occurred due to invalid input."
    default_code: int = 110


class UnitError(InputError):
    """An error occurred due to an invalid unit."""

    default_message: str = "An error occurred due to an invalid unit."
    default_code: int = 111


class FileError(BaseError):
    """An error occurred during a file operation."""

    default_message: str = "An error occurred during a file operation."
    default_code: int = 120


class FileExistsError(BaseError):
    """An error where a file already exists."""

    default_message: str = "An error where a file already exists."
    default_code: int = 120


class QueryError(BaseError):
    """An error occurred during a query operation."""

    default_message: str = "An error occurred during a query operation."
    default_code: int = 130


class DevelopmentError(BaseError):
    """An error occurred due to poor development. Contact the developers."""

    default_message: str = "An error occurred due to poor development."
    default_code: int = 900


# %%
