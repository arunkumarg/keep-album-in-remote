#!/bin/bash

# Backup Drive Organizer Uninstaller v1.0.1

echo "🗑️  Uninstalling Backup Drive Organizer"

INSTALL_LOCATIONS=(
    "/usr/local/bin/backup-drive-organizer"
    "$HOME/bin/backup-drive-organizer"
    "./backup-drive-organizer"
)

for location in "${INSTALL_LOCATIONS[@]}"; do
    if [[ -f "$location" ]]; then
        echo "🔍 Found installation: $location"

        if [[ "$location" == "/usr/local/bin/backup-drive-organizer" ]]; then
            echo "🔐 Administrator access required"
            sudo rm "$location" && echo "✅ Removed $location"
        else
            rm "$location" && echo "✅ Removed $location"
        fi
    fi
done

echo "🎯 Uninstallation completed"
echo "💡 Manually remove any organized backup folders if desired"
