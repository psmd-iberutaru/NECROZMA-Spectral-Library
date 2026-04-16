"""Module used for many different types of conversions and parsing.

This module stores functions made for conversion, both in data type and in
actual value based on astronomical equivalences."""

import astropy.units

# isort: split
import sparroworcinus_necrozma as necrozma
from sparroworcinus_necrozma.library import hint
from sparroworcinus_necrozma.library import status

# isort: split


def parse_unit(unit_input: str | hint.Unit | None) -> hint.Unit:
    """Parse a unit string to an Astropy Unit class.

    Although for most cases, it is easier to use the Unit instantiation class
    directly, Astropy does not properly understand some unit conventions so
    we need to parse them in manually. Because of this, we just build a unified
    interface for all unit strings in general.

    Parameters
    ----------
    unit_input : str or Astropy Unit or None.
        The unit input (typically a string) to parse into an Astropy unit.
        If it is None, then we return a dimensionless quantity unit.

    Returns
    -------
    unit_instance : Unit
        The unit instance after parsing.

    """
    # If it is already a unit, just return it.
    if isinstance(unit_input, astropy.units.UnitBase):
        return unit_input

    # We check for a few input cases which Astropy does not natively know
    # but we do.
    # ...for dimensionless unit entries...
    unit_input = "" if unit_input is None else unit_input
    # ...for flams, the unit of spectral density over wavelength...
    unit_input = "erg / (AA cm^2 s)" if unit_input == "flam" else unit_input

    # Finally, converting the string.
    try:
        unit_instance = astropy.units.Unit(unit_input, parse_strict="raise")
    except ValueError:
        # The unit string provided is likely not something we can parse.
        raise status.UnitError(
            f"Unit string {unit_input} is not a valid unit string that we can"
            " parse."
        )

    # All done.
    return unit_instance


def convert_units(
    value: float | hint.NDArray,
    value_unit: hint.Unit | str,
    result_unit: hint.Unit | str,
) -> float | hint.NDArray:
    """Convert a value from one unit to another unit.

    We convert values using Astropy, however, we only convert raw numbers and
    so we do not handle Quantity variables. The unit arguments are parsed
    with :py:func:`parse_astropy_unit` if it is not a unit. This function is
    vectorized properly, of course, as it is generally just multiplication.

    Parameters
    ----------
    value : float or ndarray
        The value to convert.
    value_unit : Unit or str
        The unit of the value we are converting. Parsing is attempted if it
        is not an Astropy Unit.
    result_unit : Unit or str
        The unit that we are converting to. Parsing is attempted if it
        is not an Astropy Unit.

    Returns
    -------
    result : float or ndarray
        The result after the unit conversion.

    """
    # We parse the units so we can use Astropy to do the unit conversions.
    value_unit = parse_unit(unit_input=value_unit)
    result_unit = parse_unit(unit_input=result_unit)

    # Determine the conversion factor and convert between the two.
    try:
        conversion_factor = float(value_unit.to(result_unit))
    except astropy.units.UnitConversionError as error:
        # The unit failed to convert. Astropy's message is actually pretty
        # informative so we bootstrap it.
        astropy_error_message = str(error)
        raise status.UnitError(
            f"Failed to convert from {value_unit} to"
            f" {result_unit}: {astropy_error_message}"
        )

    # Applying the conversion.
    result = value * conversion_factor
    return result
