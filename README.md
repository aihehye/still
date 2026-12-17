# Clear Home

Android 13+ launcher preview built for a POCO X7 Pro. Open Clear Home from the existing launcher to preview without changing defaults. Swipe up for all apps, tap Search to filter, and long-press an app to assign a home or dock position.

The background and icon lighting use Android RuntimeShader. Icons use monochrome or foreground artwork with a grayscale or initial fallback. Package broadcasts refresh the drawer. No network permission, external icon service or wallpaper write is used.

Build with Windows PowerShell using ./build.ps1, JDK 17, Android SDK platform 35, build-tools 36.0.0 and the standard local Android debug keystore. The script creates a debug-signed ClearHome.apk. Updating the installed copy requires the same signing key.

This prototype is for a portrait phone and the current Android user. It does not implement widgets, notification badges, folders or work profiles.
