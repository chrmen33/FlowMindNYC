# flowmindnyc.com: live site source

This `site` branch holds exactly what is live on flowmindnyc.com (Netlify site `cosmic-arithmetic-a44e1f`, account cmmarketingvibezz@gmail.com, team FlowMindNYC).

- `index.html`: Tech Desk AI homepage, live since December 27, 2026. To add a project, link or saved spot, edit the lists in the script at the bottom.
- `logo.jpg`, `reel.jpg`, `proof.jpg`, `fail.jpg`, `cris.jpg`: homepage pictures
- `tiktok-callback/index.html` and `tiktok*.txt`: TikTok sign-in and site check; don't remove
- `terms/index.html`: terms of service at https://flowmindnyc.com/terms/ (required by TikTok app review)
- `privacy/index.html`: privacy policy at https://flowmindnyc.com/privacy/ (required by the Google "FlowMind Publisher" app and the YouTube API audit; don't remove)

## Deploying
The site is deployed with **Netlify Drop**, which replaces *every* file. Always deploy the whole folder (or a zip of it), never a single HTML file, or the privacy page disappears.

1. Edit files here, commit.
2. Zip everything in the folder except `README.md`.
3. Netlify → Deploys → drag the zip onto the drop area.

The `gh-pages` branch is separate (Quiet Window Uploader pages on GitHub Pages).

## Going back to the old site
The AI Front Desk homepage is in this branch's history at commit `44f28a3`.
