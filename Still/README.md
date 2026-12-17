# Still | Private POCO X7 Pro icon study

Still.mtz contains the icon module and metadata only. No system UI, launcher layout, wallpaper, fonts or lock screen are included. Mist.png is a separate 1220 x 2712 wallpaper. Compare.html shows the concept alongside the video. The search bar and dock are illustrative.

Coverage.csv lists the 141 launcher components found over ADB, including the two entries under com.android.contacts. Each hash refers to the PNG inside the icons archive. The generic mask, background and grayscale rule target new apps. Their appearance and persistence have not been tested on HyperOS. Static calendar and clock artwork cannot update in real time.

For a local rebuild, run python release.py from the project root with the existing private build/art cache and build/apps.txt. Dependencies are Pillow, OpenCV, numpy and resvg-py. Build inputs include local app identifiers and artwork. Keep these files private.
