# Color and delivery

## Preserve original HDR

A tested iPhone source reports HEVC, yuv420p10le, bt2020nc, arib-std-b67, bt2020: 10-bit Rec.2100 HLG. Apple Photos maps HDR to the Mac display; unmanaged Resolve can look washed out even without Photos adjustments. Inspect sources rather than assuming all clips are HDR.

~~~sh
ffprobe -v error -select_streams v:0 \
  -show_entries stream=codec_name,pix_fmt,color_space,color_transfer,color_primaries \
  -of json media/IMG_1833.MOV
~~~

## Resolve color management

Suggested starting point: DaVinci YRGB Color Managed, automatic off, Custom processing, Rec.2100 HLG input for confirmed HLG clips (assign mixed sources individually), DaVinci Wide Gamut / Intermediate timeline, Rec.709 Gamma 2.4 output for SDR. Check tone mapping and gamut mapping visually. On Mac, consider Use Mac Display Color Profiles for Viewers in preferences. Do not use saturation to compensate for an incorrect input transform. SDR and HDR previews need not match Apple Photos brightness.

For HDR delivery switch the actual output transform to Rec.2100 HLG and verify the export tags; tagging alone is not a conversion.

## Starting render presets

| Setting | Reel SDR | YouTube vertical HDR | YouTube triptych SDR (NYI layout) |
| --- | --- | --- | --- |
| Canvas | 1080 × 1920 | 1080 × 1920 | 3840 × 2160 |
| fps | 30 | 30 | 30 |
| Container | MP4 | MP4 | MP4 |
| Codec | H.264 | HEVC Main10 | H.264 |
| Color | Rec.709 | Rec.2100 HLG | Rec.709 |
| Bit depth | 8 | 10 | 8 |
| Suggested video bitrate | 15 Mbps | 20 Mbps | 45 Mbps |
| Audio | AAC 48 kHz, 320 kbps | same | same |

These are starting points, not platform limits or guarantees of HDR playback. Prefer SDR for consistent delivery; compare a short SDR and HDR test on the phone and target platform before committing to a full render. Enable highest-quality uploads in Instagram where available. Check current platform duration limits and music rights before publishing. Use music licensed for the intended use or the platform's licensed library where appropriate. The composer does not render, grade or enforce platform limits today.
