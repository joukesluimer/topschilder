# Tool-renders (Blender Cycles)

Bron van `fotos/renders/tool-{kleuren,calculator,inspiratie}-{1600,800,400}.webp`.
Alles is procedureel (geen HDRI's, geen gedownloade assets): Nishita-hemel, Principled-materialen
met procedurele textuur, losse stenen met voegen, en de rekwisieten (verfblik, kwast, tape, loper).

Renderen (Blender 4.5 LTS, CPU):

    "/Applications/Blender 4.5.app/Contents/MacOS/Blender" -b --factory-startup -t 3 \
        --python renders/blender/ts_tools.py -- kleuren 128

Scènes: `kleuren`, `calculator`, `inspiratie`. Optioneel derde argument = schaal (bv. `0.3`) voor
een snelle proef; zet dan `TS_PROEF=<map>`, dan wordt er niets in `fotos/` overschreven.
`TS_KEEP=<map>` bewaart de ruwe PNG. Nabewerking (lensvervorming, CA, vignet, korrel) en het
wegschrijven als WebP in drie maten zitten in `ts_lib.py`.

De oudere three.js-scènes (`renders/a-*.html`, `a-real.js`) staan er nog, maar zijn niet meer de bron.
In de site blijven de beelden gemarkeerd als "Illustratie (3D-render)".
