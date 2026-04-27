# ImageMagick Setup Guide

MoviePy uses ImageMagick under the hood to render text overlays (`TextClip`).  
You **must** install ImageMagick and update its security policy before subtitles will work.

---

## Windows

1. **Download** the installer from <https://imagemagick.org/script/download.php#windows>.  
   Choose the **"Win64 dynamic at 16 bits-per-pixel"** version (the `.exe` installer).
2. During installation, **check** the box:  
   ☑ *Install legacy utilities (e.g. convert)*
3. After installation, add ImageMagick's install directory (e.g. `C:\Program Files\ImageMagick-7.x.x-Q16-HDRI`) to your **PATH** environment variable if the installer did not do it automatically.
4. **Update `policy.xml`** — open the file located at:
   ```
   C:\Program Files\ImageMagick-7.x.x-Q16-HDRI\policy.xml
   ```
   Find any line that reads:
   ```xml
   <policy domain="path" rights="none" pattern="@*"/>
   ```
   Change `rights="none"` to `rights="read|write"`:
   ```xml
   <policy domain="path" rights="read|write" pattern="@*"/>
   ```
5. Verify:
   ```powershell
   magick --version
   ```

---

## Linux (Ubuntu / Debian)

```bash
sudo apt update
sudo apt install -y imagemagick

# Fix the security policy
sudo sed -i 's/rights="none" pattern="@\*"/rights="read|write" pattern="@*"/' /etc/ImageMagick-6/policy.xml
```

---

## macOS

```bash
brew install imagemagick
```

No policy changes are typically required on macOS.

---

## Verify MoviePy Integration

```python
from moviepy.editor import TextClip
clip = TextClip("Hello", fontsize=70, color="white")
print("TextClip created successfully!")
clip.close()
```

If this runs without errors, you're all set.
