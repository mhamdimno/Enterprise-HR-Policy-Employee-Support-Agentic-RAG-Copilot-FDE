# Vercel as a front door (not a host)

Vercel cannot run this app natively: a Hobby function bundle is limited to 250 MB
uncompressed, and the runtime here is ~544 MB (457 MB site-packages + 87 MB ONNX
model), needs a writable vector index and a long cold start.

What Vercel *can* do for free is proxy to the Render backend through a rewrite.
No serverless function is involved, so no bundle limit applies.

## Steps

1. Deploy the backend on Render first (see `../README.md`), e.g.
   `https://anmg-hr-copilot.onrender.com`.
2. Point this folder at it:

   ```bash
   cd deploy/vercel
   ./set-target.sh https://anmg-hr-copilot.onrender.com
   ```

3. Deploy the folder:

   ```bash
   npx vercel --prod        # or import the folder in the Vercel dashboard
   ```

4. Open `https://<project>.vercel.app` — it serves the app, `/static`, `/api/*`
   and the OpenAPI docs.

## Trade-offs

- The Vercel URL inherits Render's free-tier cold start (~20–40 s after 15 min idle).
- Your Render service must stay public; the Vercel rewrite is public too.
- This adds one network hop; set the Render region close to your users (or to
  Vercel's default region) to keep latency low.
- A custom domain on Vercel works the same way — point DNS at Vercel, not Render.

If you later need a fully Vercel-native deployment, the stack would have to change:
hosted embedding API instead of local ONNX, Qdrant Cloud instead of embedded
storage, and a dependency diet to get under 250 MB. That is a different
architecture, not a deployment tweak.
