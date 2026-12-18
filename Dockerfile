FROM node:22-bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends python3 && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY --chown=node:node public ./public
COPY --chown=node:node server.mjs team-arena.mjs question-selection.mjs judge.py bank.json package.json ./
COPY scripts/variants.mjs scripts/vendor-three.mjs ./scripts/
RUN npm install --omit=dev --package-lock=false --no-audit --no-fund && node scripts/vendor-three.mjs && test -s public/vendor/three/three.module.js && chown -R node:node /app/public/vendor/three
RUN mkdir /data && chown node:node /data
USER node
ENV NODE_ENV=production PORT=5173 STATE_FILE=/data/state.json
VOLUME /data
EXPOSE 5173
CMD ["node","server.mjs"]
