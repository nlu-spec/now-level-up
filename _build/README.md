# Build tooling (optional)
Generated pages are plain static HTML in the site root. To regenerate:
- `npm i gsap@3.12.5 lenis@1.1.13 split-type@0.3.4 three@0.160.0 esbuild`
- JS:  `esbuild src/js/main.js --bundle --splitting --format=esm --minify --outdir=../assets/js`
- CSS: `esbuild src/css/nlu.css --minify --outfile=../assets/css/nlu.css`
- Pages: `python3 build.py` (reads the ORIGINAL project path set in `SRC`, needs beautifulsoup4).
