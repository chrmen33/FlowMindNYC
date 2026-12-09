# flowmindnyc.com: live site source

This `site` branch holds exactly what is live on flowmindnyc.com (Netlify site `cosmic-arithmetic-a44e1f`, account cmmarketingvibezz@gmail.com, team FlowMindNYC).

- `index.html`: homepage (same file as `~/Downloads/FlowMind-NYC-Live-2026-12-06.html`)
- `terms/index.html`: terms of service at https://flowmindnyc.com/terms/ (required by TikTok app review)
- `privacy/index.html`: privacy policy at https://flowmindnyc.com/privacy/ (required by the Google "FlowMind Publisher" app and the YouTube API audit; don't remove)

## Deploying
The site is deployed with **Netlify Drop**, which replaces *every* file. Always deploy the whole folder (or a zip of it), never a single HTML file, or the privacy page disappears.

1. Edit files here, commit.
2. Zip the folder contents (`index.html`, `privacy/`, `terms/`).
3. Netlify → Deploys → drag the zip onto the drop area.

The `gh-pages` branch is separate (Quiet Window Uploader pages on GitHub Pages).
