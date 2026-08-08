yaml = r"""name: Build Android APK

on:
  push:
    branches:
      - main
      - master
  pull_request:
    branches:
      - main
      - master
  workflow_dispatch:

jobs:
  build:
    runs-on: ubuntu-latest

    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Setup Java
        uses: actions/setup-java@v3
        with:
          distribution: 'zulu'
          java-version: '17'
          cache: 'gradle'

      - name: Make gradlew executable
        run: chmod +x ./gradlew

      - name: Build Debug APK
        run: ./gradlew assembleDebug

      # To build a signed release APK using your own keystore file, follow these steps:
      # 1. Base64 encode your .jks file: `base64 -i your_keystore.jks > keystore_base64.txt`
      # 2. Add the following secrets to your GitHub repository (Settings > Secrets and variables > Actions):
      #    - KEYSTORE_BASE64: The content of keystore_base64.txt
      #    - KEYSTORE_PASSWORD: The password for your keystore
      #    - KEY_ALIAS: The key alias name
      #    - KEY_PASSWORD: The password for the specific key alias
      - name: Decode Keystore and create local.properties
        env:
          KEYSTORE_BASE64: ${{ secrets.KEYSTORE_BASE64 }}
          KEYSTORE_PASSWORD: ${{ secrets.KEYSTORE_PASSWORD }}
          KEY_ALIAS: ${{ secrets.KEY_ALIAS }}
          KEY_PASSWORD: ${{ secrets.KEY_PASSWORD }}
        run: |
          if [ ! -z "$KEYSTORE_BASE64" ]; then
            echo "$KEYSTORE_BASE64" | base64 --decode > release_keystore.jks
            echo "KEYSTORE_FILE=release_keystore.jks" >> local.properties
            echo "KEYSTORE_PASSWORD=$KEYSTORE_PASSWORD" >> local.properties
            echo "KEY_ALIAS=$KEY_ALIAS" >> local.properties
            echo "KEY_PASSWORD=$KEY_PASSWORD" >> local.properties
          fi

      - name: Build Release APK
        # If secrets are not provided, this will build an unsigned release APK (app-release-unsigned.apk)
        # If secrets are provided, this will build a signed release APK (app-release.apk)
        run: ./gradlew assembleRelease
        continue-on-error: true

      - name: Extract Version Name
        id: get_version
        run: |
          VERSION_NAME=$(grep -oP 'versionName = "\K[^"]+' app/build.gradle.kts)
          echo "VERSION_NAME=$VERSION_NAME" >> $GITHUB_ENV
          echo "tag=v$VERSION_NAME" >> $GITHUB_ENV

      - name: Release APK if tag matches
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: |
          TAG="${{ env.tag }}"
          if gh release view "$TAG" > /dev/null 2>&1; then
            echo "Release $TAG exists. Checking assets."
            gh release view "$TAG" --json assets -q '.assets[] | "\(.name)|\(.downloadCount)"' > assets_info.txt

            # Find the release APK that was built. It could be signed or unsigned.
            APK_PATH=$(find app/build/outputs/apk/release -name "*.apk" | head -n 1)

            if [ -n "$APK_PATH" ]; then
              APK_NAME=$(basename "$APK_PATH")
              ASSET_INFO=$(grep "$APK_NAME" assets_info.txt || true)

              if [ -n "$ASSET_INFO" ]; then
                DOWNLOAD_COUNT=$(echo "$ASSET_INFO" | cut -d'|' -f2)
                if [ "$DOWNLOAD_COUNT" -lt 5 ]; then
                  echo "Download count ($DOWNLOAD_COUNT) is less than 5. Deleting old asset $APK_NAME..."
                  gh release delete-asset "$TAG" "$APK_NAME" -y
                  echo "Uploading new asset $APK_NAME..."
                  gh release upload "$TAG" "$APK_PATH" --clobber
                else
                  echo "Download count ($DOWNLOAD_COUNT) is 5 or more. Not overwriting."
                fi
              else
                echo "Asset $APK_NAME not found in release. Uploading new..."
                gh release upload "$TAG" "$APK_PATH" --clobber
              fi
            else
              echo "No Release APK found to upload."
            fi
          else
            echo "Release $TAG does not exist. Skipping release upload."
          fi

      - name: Upload Debug APK artifact
        uses: actions/upload-artifact@v4
        with:
          name: Debug-APK
          path: app/build/outputs/apk/debug/*.apk

      - name: Upload Release APK artifact
        uses: actions/upload-artifact@v4
        with:
          name: Release-APK
          path: app/build/outputs/apk/release/*.apk
"""
with open('.github/workflows/build_apk.yml', 'w') as f:
    f.write(yaml)
