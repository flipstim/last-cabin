# last-cabin

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](https://github.com/nlamirault/last-cabin/blob/main/LICENSE)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/nlamirault/last-cabin/badge)](https://scorecard.dev/viewer/?uri=github.com/nlamirault/last-cabin)

**Dernière benne** is a 3D downhill ski and snowboard racing game in French, built with
[Three.js](https://threejs.org) and served as static files from `src/`. Three.js r170 and the
Saira Condensed font are vendored in `src/vendor/`, and `tools/` holds the scripts that made
the textures and models, kept for reference.

## Features

- Pick Inès on skis or Marius on a snowboard and race your rival down an alpine piste at
  golden hour.
- Slide through hairpins, hit jumps and pass slower skiers to catch the last gondola.
- Realistic snow, eroded peaks and textured firs; playable with keyboard or touch.
- Run it locally with any static HTTP server, for example:

```sh
make serve
# or: python3 -m http.server 8000 --directory src
```

Then open <http://localhost:8000>.

## Deploy

The game runs on Cloudflare Workers Static Assets at <https://last-cabin.flipstim.xyz>.
Cloudflare Workers Builds deploys every push to `main` with `npx wrangler deploy`, using
[wrangler.jsonc](wrangler.jsonc) for the Worker name, the `src/` assets and the custom domain.
To serve the game locally as Cloudflare does, run `npx wrangler@4 dev` and open
<http://localhost:8787>.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
See [CONTRIBUTING](CONTRIBUTING.md)

## License

See [LICENSE](LICENSE). Third-party licences ship with the game in
[src/licences/](src/licences/): characters (Microsoft Rocketbox, MIT), firs and rocks
(Poly Haven, CC0), Three.js (MIT) and the Saira Condensed font (OFL 1.1).
