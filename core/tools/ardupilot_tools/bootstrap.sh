#!/usr/bin/env bash

# Immediately exit on errors
set -e

# Create the logs folder before ardupilot so we prevent a Filebrowser error if the user opens it
# before arming the vehicle for the first time.
if [ -z "$NOSUDO" ]; then
    $SUDO mkdir -p /root/.config/ardupilot-manager/firmware/logs/
fi

# Download firmware defaults
AUTOPILOT_DEFAULT_FIRMWARE_PATH="$HOME/blueos-files/ardupilot-manager/default"

download_if_not_exists() {
    local url=$1
    local dest=$2

    if [ ! -f "$dest" ]; then
        echo "Downloading $url to $dest"
        mkdir -p "$(dirname "$dest")"
        wget -q "$url" -O "$dest" && echo "Downloaded $dest" &
    else
        echo "File $dest already exists. Skipping download."
    fi
}

download_if_not_exists "https://firmware.ardupilot.org/Sub/stable-4.5.3/navigator/ardusub" \
                       "$AUTOPILOT_DEFAULT_FIRMWARE_PATH/ardupilot_navigator"

download_if_not_exists "https://firmware.ardupilot.org/Sub/stable-4.5.3/navigator64/ardusub" \
                       "$AUTOPILOT_DEFAULT_FIRMWARE_PATH/ardupilot_navigator64"

download_if_not_exists "https://firmware.ardupilot.org/Sub/stable-4.5.3/Pixhawk1/ardusub.apj" \
                       "$AUTOPILOT_DEFAULT_FIRMWARE_PATH/ardupilot_pixhawk1"

download_if_not_exists "https://firmware.ardupilot.org/Sub/stable-4.5.3/Pixhawk4/ardusub.apj" \
                       "$AUTOPILOT_DEFAULT_FIRMWARE_PATH/ardupilot_pixhawk4"

# CPS Signal board firmware (ArduSub built for the CPSSignal / CPSSignal64 boards)
# ships with the image, since it is not on firmware.ardupilot.org
CPS_FIRMWARE_PATH="$(dirname "$(readlink -f "$0")")/cps"
mkdir -p "$AUTOPILOT_DEFAULT_FIRMWARE_PATH"
for firmware in ardupilot_cpssignal ardupilot_cpssignal64; do
    install -m 755 "$CPS_FIRMWARE_PATH/$firmware" "$AUTOPILOT_DEFAULT_FIRMWARE_PATH/$firmware"
done

# Wait for all background jobs to finish
wait
echo "All downloads completed."
