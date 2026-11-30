Sort pages of a PDF that contain colour from others.
Writes `grey_pages.pdf` and `colour_pages.pdf` next to the input file.

The threshold is compared with a measurement of how far each pixel is from a shade of grey (where all colour channel values are the same). If a page contains a pixel that is exceeds the threshold, it is counted as a colour page. Increase it to decrease sensitivity to slightly coloured pixels.

## Dependencies:

- `pdftoppm`
- Python packages:
  - `pypdf`
  - `pillow`
  - `numpy`

## Usage:

```
python3 split-pdf-by-colour.py input.pdf [--dpi 100] [--threshold 30]
```
