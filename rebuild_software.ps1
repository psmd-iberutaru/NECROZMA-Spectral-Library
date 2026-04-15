# Rebuild the main Necrozma software and install it as a package.

# We need to go into the Software directory to run the build commands.
# We'll save the current directory so we can return to it later.
$previous_path = Get-Location
Set-Location -Path "./Software"

# Check if pip is installed, and install it if not.
if (-not (Get-Command pip -ErrorAction SilentlyContinue)) {
    Write-Host "Python pip is not installed. Installing pip..."
    python -m ensurepip --upgrade
}

# Check if hatch is installed, and install it if not.
pip install hatch


# Using hatch to up the version to a new development version; which is mostly
# used so that we can rebuild the software and install it even if it is 
# already installed on this system.
hatch version dev

# Some quick formatting.
hatch run format

# Build the software using hatch.
hatch clean
hatch build

# Install the software as a user package.
$necrozma_package = Get-ChildItem -Path "dist/sparroworcinus_necrozma-*.whl" | Select-Object -First 1
if ($null -eq $necrozma_package) {
    Write-Host "Could not find the wheel; did the build fail?"
    Set-Location -Path $previous_path
    exit 1
}
pip install $necrozma_package.FullName

# And return to the original directory.
Set-Location -Path $previous_path