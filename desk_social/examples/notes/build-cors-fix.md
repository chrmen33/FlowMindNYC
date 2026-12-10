# Broke the uploader on CORS

Shipped a Quiet Window path that rejected the browser preflight.
Traced it, fixed the allow-origin header, and re-tested the upload.

Build → break → fix. Desk notes for the next post.
