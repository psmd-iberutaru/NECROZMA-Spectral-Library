"""This module contains functions which query online resources for simple data.

This module only contains functions for online resources. For offline
or local data querying of databases, see the "database.py" module.
"""

import astropy.coordinates
import astroquery.simbad
import re

# isort: split
import sparroworcinus_necrozma as necrozma
from sparroworcinus_necrozma.library import hint
from sparroworcinus_necrozma.library import status

# isort: split


def query_necrozma_name(target_name: str) -> str | hint.NecrozmaStatus:
    """Query the common NECROZMA target name provided some initial name.

    This function queries the SIMBAD data for the provided
    initial name, and returns the common NECROZMA target name. This is used to
    ensure that the target names in NECROZMA are consistent, and can be easily cross-referenced with other databases.

    Parameters
    ----------
    target_name : str
        The initial target name to query and find the right name for.


    Return
    ------
    necrozma_name : str
        The NECROZMA target name corresponding to the provided initial name.
    """
    # The SIMBAD instance to use for this query.
    simbad = astroquery.simbad.Simbad()

    # Getting the target identifiers.
    target_identifiers = simbad.query_objectids(target_name)
    # As a list... because this is easier to work with.
    target_identifiers_list = target_identifiers["id"].tolist()

    # If there are no target identifiers, then it is not present in SIMBAD,
    # and we cannot find the NECROZMA target name for it.
    if len(target_identifiers_list) == 0:
        raise status.QueryError(
            f"Initial Target name {target_name} does not have any identifiers"
            " in SIMBAD."
        )

    # Now, we need to find the right identifier which corresponds to the
    # NECROZMA target name. We use a ranking of different catalogs, as we cannot
    # guarantee that a particular catalog will have all targets.
    def _in_catalog(catalog_regex: str) -> tuple[status.NecrozmaStatus, str]:
        """Check if the target is in the provided catalog using RegEx."""
        # The regex pattern to search for, which is the catalog name followed by a space and then some numbers.
        for identifier in target_identifiers_list:
            if re.match(catalog_regex, identifier):
                return status.Success(), identifier
        return status.NoEntryFailure(), ""

    # The catalog search, in order of preference.
    # These regexes are used to match the identifiers in the SIMBAD data
    # per the Dictionary of Nomenclature of Celestial Objects specifications,
    # and are ordered by preference for the NECROZMA target names.
    catalog_regexes = [
        # Henry Draper
        r"^HD\s\d{0,6}[A-Z]?[a-z]?",
        # Smithsonian Astrophysical Observatory Star Catalog
        r"^SAO\s\d{0,6}",
        # Harvard Bright Star Catalog
        r"^HR\s\d{0,4}[a-zA-Z]{0,2}",
        # Fifth and Sixth Fundamental Katalogs
        r"^FK\s\d{0,4}",
        # The Hipparcos (Input) Catalog
        r"^HIC\s\d{0,6}",
        r"^HIP\s\d{0,6}[A-Z]?",
        # Bonner Durchmusterung
        r"^BD\s?[+-]\d{0,2}\s*\d{0,5}[a-zA-Z]?",
    ]

    for catalogdex in catalog_regexes:
        status, necrozma_name = _in_catalog(catalog_regex=catalogdex)
        # If we find a matching name, then we are done.
        if status:
            return necrozma_name

    # If we get here, then we couldn't find a matching identifier in any of
    # the catalogs.
    raise status.QueryError(
        f"Initial Target name {target_name} does not have a preferred NECROZMA"
        " catalog identifier."
    )
    return status.ExceptionReturnFailure()


def query_coordinates(target_name: str) -> hint.SkyCoord | hint.NecrozmaStatus:
    """Query the coordinates of a target given some initial name.

    This function queries the SIMBAD data for the provided target name,
    parsed and returned as a SkyCoord. We assume the usage of the ICRS
    standard.

    Parameters
    ----------
    target_name : str
        The target name which we are querying the coordinates for.


    Return
    ------
    coordinates : SkyCoord
        The IRCS coordinates of the target, as a SkyCoord object.
    """
    # The SIMBAD instance to use for this query.
    simbad = astroquery.simbad.Simbad()

    # Querying the actual data.
    target_simbad_query = simbad.query_object(target_name)

    # If there is no entry for the target, that is, the entry is blank, then
    # we cannot find the coordinates for it.
    if len(target_simbad_query) == 0:
        raise status.QueryError(
            f"Target name {target_name} does not have an entry in SIMBAD, so"
            " we cannot find its coordinates."
        )
    elif len(target_simbad_query) == 1:
        # All good.
        target_simbad_entry = target_simbad_query[0]
    elif len(target_simbad_query) >= 2:
        # There are too many entries, this is not normal.
        raise status.QueryError(
            f"Target name {target_name} has multiple entries in SIMBAD. Please"
            " check the SIMBAD data for this target."
        )
    else:
        # The data should not get here.
        raise status.DevelopmentError(
            "All cases should have been accounted for."
        )

    # Getting the data...
    ra_deg = target_simbad_entry["ra"]
    dec_deg = target_simbad_entry["dec"]

    # Parsing the data into a SkyCoord object.
    coordinates = astropy.coordinates.SkyCoord(
        ra=ra_deg, dec=dec_deg, unit="deg", frame="icrs"
    )
    # All done.
    return coordinates


def query_spectral_type(target_name: str) -> str | hint.NecrozmaStatus:
    """Query the spectral type of a target given some initial name.

    This function queries the SIMBAD data for the provided target name,
    and returns the spectral type of the target.

    Parameters
    ----------
    target_name : str
        The target name which we are querying the spectral type for.


    Return
    ------
    spectral_type : str
        The spectral type of the target.
    """
    # The SIMBAD instance to use for this query.
    simbad = astroquery.simbad.Simbad()
    simbad.add_votable_fields("sp_type")

    # Querying the actual data.
    target_simbad_query = simbad.query_object(target_name)

    # If there is no entry for the target, that is, the entry is blank, then
    # we cannot find the spectral type for it.
    if len(target_simbad_query) == 0:
        raise status.QueryError(
            f"Target name {target_name} does not have an entry in SIMBAD, so"
            " we cannot find its spectral type."
        )
    elif len(target_simbad_query) == 1:
        # All good.
        target_simbad_entry = target_simbad_query[0]
    elif len(target_simbad_query) >= 2:
        # There are too many entries, this is not normal.
        raise status.QueryError(
            f"Target name {target_name} has multiple entries in SIMBAD. Please"
            " check the SIMBAD data for this target."
        )
    else:
        # The data should not get here.
        raise status.DevelopmentError(
            "All cases should have been accounted for."
        )

    # Getting the data...
    spectral_type = target_simbad_entry["sp_type"]

    return spectral_type


def query_parallax(target_name: str) -> float | hint.NecrozmaStatus:
    """Query the parallax of a target given some initial name.

    This function queries the SIMBAD data for the provided target name,
    and returns the parallax of the target in arcseconds.

    Parameters
    ----------
    target_name : str
        The target name which we are querying the parallax for.


    Return
    ------
    parallax : float
        The parallax of the target in arcseconds.
    """
    # The SIMBAD instance to use for this query.
    simbad = astroquery.simbad.Simbad()
    simbad.add_votable_fields("parallax")

    # Querying the actual data.
    target_simbad_query = simbad.query_object(target_name)

    # If there is no entry for the target, that is, the entry is blank, then
    # we cannot find the parallax for it.
    if len(target_simbad_query) == 0:
        raise status.QueryError(
            f"Target name {target_name} does not have an entry in SIMBAD, so"
            " we cannot find its parallax."
        )
    elif len(target_simbad_query) == 1:
        # All good.
        target_simbad_entry = target_simbad_query[0]
    elif len(target_simbad_query) >= 2:
        # There are too many entries, this is not normal.
        raise status.QueryError(
            f"Target name {target_name} has multiple entries in SIMBAD. Please"
            " check the SIMBAD data for this target."
        )
    else:
        # The data should not get here.
        raise status.DevelopmentError(
            "All cases should have been accounted for."
        )

    # Getting the data. They have it in milliarcseconds...
    parallax_mas = target_simbad_entry["plx_value"]
    # ...so we convert it to arcseconds, as specified.
    parallax = necrozma.library.convert.convert_units(
        value=parallax_mas,
        value_unit="mas",
        result_unit="arcsec",
    )
    parallax = float(parallax)

    return parallax
