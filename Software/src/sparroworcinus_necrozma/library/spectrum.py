"""The module which has the spectral container for storing spectral data.

We store both the spectral data, and any associated header metadata, all
within a few containers.
"""

import numpy as np
import astropy.table

# isort: split
import sparroworcinus_necrozma as necrozma
from sparroworcinus_necrozma.library import hint
from sparroworcinus_necrozma.library import status

# isort: split


class NecrozmaSpectrum:
    """Container to store spectral data.

    This is a unified container for storing spectral data. Though it is
    more of a simple wrapper and storage, the abstraction is useful.
    """

    wavelength: hint.NDArray
    """The wavelength array of the spectrum, in Angstroms."""

    flux: hint.NDArray
    """The flux array of the spectrum, in erg / (AA cm^2 s); i.e. FLAMS."""

    error: hint.NDArray
    """The error array of the spectrum, in erg / (AA cm^2 s); i.e. FLAMS."""

    mask: hint.NDArray
    """The mask array of the spectrum, where True indicates a masked value."""

    header: NecrozmaHeader | None = None
    """The header metadata associated with this spectrum. We use its own 
    container for portability."""

    def __init__(
        self: NecrozmaSpectrum,
        wavelength: hint.NDArray,
        flux: hint.NDArray,
        error: hint.NDArray | None = None,
        mask: hint.NDArray | None = None,
        header: NecrozmaHeader | None = None,
    ) -> None:
        """Initialize the spectrum container.

        Parameters
        ----------
        wavelength : NDArray
            The wavelength array of the spectrum, in Angstroms.
        flux : NDArray
            The flux array of the spectrum, in erg / (AA cm^2 s); i.e. FLAMS.
        error : NDArray, default = None
            The error array of the spectrum, in erg / (AA cm^2 s); i.e. FLAMS.
            If None, we assume a zero-based error array.
        mask : NDArray, default = None
            The mask array of the spectrum, where True indicates a masked value.
            If None, assume a full False mask array.
        header : NecrozmaHeader, default = None
            The header metadata associated with this spectrum.
        """
        # We store all of the data, converting as needed.
        self.wavelength = np.asarray(wavelength)
        self.flux = np.asarray(flux)
        self.error = (
            np.asarray(error)
            if error is not None
            else np.zeros_like(self.wavelength)
        )
        self.mask = (
            np.asarray(mask, dtype=bool)
            if mask is not None
            else np.zeros_like(self.wavelength, dtype=bool)
        )
        self.header = header

    @classmethod
    def read(cls: type[NecrozmaSpectrum], filename: str) -> NecrozmaSpectrum:
        """Read a spectrum data file, we utilize ecsv files.

        This function reads a spectrum data file, one written by this same
        module. See importing based functionality to convert from other
        formats. Though, frankly, other scripts should be handling that
        conversion.

        Parameters
        ----------
        filename : str
            The filename of the spectrum data file to read. We expect an ecsv
            file, as written by this same module.

        Returns
        -------
        spectrum : NecrozmaSpectrum
            The spectrum container after reading the data file.
        """
        # We use Astropy to do the heavy lifting for the most part.
        spectrum_table = astropy.table.Table.read(
            filename, format="ascii.ecsv"
        )

        # Pulling the data out for us.
        wavelength = spectrum_table["wavelength"].data
        flux = spectrum_table["flux"].data
        error = spectrum_table["error"].data
        mask = spectrum_table["mask"].data

        # We also need to retrieve header information. Though as dictionary,
        # it needs to technically be imported after.
        raw_header = spectrum_table.meta
        header = NecrozmaHeader.import_dictionary(dictionary=raw_header)

        # Constructing the spectrum container.
        spectrum = cls(
            wavelength=wavelength,
            flux=flux,
            error=error,
            mask=mask,
            header=header,
        )
        return spectrum

    def write(
        self: NecrozmaSpectrum, filename: str, overwrite: bool = False
    ) -> None:
        """Write the spectrum data to a file, we utilize ecsv files.

        This function writes the spectrum data to a file, one which can be read
        by this same module. See exporting based functionality to convert to
        other formats. Though, frankly, other scripts should be handling that
        conversion.

        Parameters
        ----------
        filename : str
            The filename of the spectrum data file to write. We will write an
            ecsv file, as readable by this same module.

        Returns
        -------
        None
        """
        # We use Astropy to do the heavy lifting for the most part.
        wavelength_column = astropy.table.Column(
            data=self.wavelength, name="wavelength", unit="AA"
        )
        flux_column = astropy.table.Column(
            data=self.flux, name="flux", unit="erg / (AA cm^2 s)"
        )
        error_column = astropy.table.Column(
            data=self.error, name="error", unit="erg / (AA cm^2 s)"
        )
        mask_column = astropy.table.Column(
            data=self.mask, name="mask", unit=None
        )

        # Exporting the header.
        if isinstance(self.header, NecrozmaHeader):
            header_dict = self.header.export_dictionary()
        elif self.header is None:
            header_dict = {}
        else:
            header_dict = dict(self.header)

        # Creating the table...
        spectrum_table = astropy.table.Table(
            [wavelength_column, flux_column, error_column, mask_column],
            meta=header_dict,
        )

        # Writing the table out as an ecsv file.
        try:
            spectrum_table.write(
                filename, format="ascii.ecsv", overwrite=overwrite
            )
        except OSError:
            raise status.FileExistsError(
                f"File {filename} already exists and overwrite is {overwrite}."
            )

        # All done.
        return None


class NecrozmaHeader:
    pass
