#! /usr/bin/env bash

nix shell n#p7zip n#appstream n#flatpak-builder --command flatpak-builder --user --install --force-clean build-dir org.nekoweb.septabee.Septabee.yaml
