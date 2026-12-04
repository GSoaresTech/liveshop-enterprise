# syntax=docker/dockerfile:1

# Node is downloaded from nodejs.org with the version read from .nvmrc, so the number is not
# repeated here. The download is checked against the SHASUMS256.txt published next to it.
FROM debian:trixie-slim AS node

RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates curl xz-utils \
    && rm -rf /var/lib/apt/lists/*

COPY .nvmrc /tmp/.nvmrc
RUN set -eu; \
    version="$(tr -d '[:space:]' < /tmp/.nvmrc | sed 's/^v//')"; \
    case "$(dpkg --print-architecture)" in \
        amd64) arch=x64 ;; \
        arm64) arch=arm64 ;; \
        *) echo "unsupported architecture" >&2; exit 1 ;; \
    esac; \
    file="node-v${version}-linux-${arch}.tar.xz"; \
    cd /tmp; \
    curl -fsSLO "https://nodejs.org/dist/v${version}/${file}"; \
    curl -fsSLO "https://nodejs.org/dist/v${version}/SHASUMS256.txt"; \
    grep " ${file}\$" SHASUMS256.txt | sha256sum -c -; \
    mkdir -p /opt/node; \
    tar -xJf "${file}" -C /opt/node --strip-components=1


FROM debian:trixie-slim AS build

# The official Node build links against libatomic. ca-certificates is for the npm registry.
RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates libatomic1 \
    && rm -rf /var/lib/apt/lists/*

COPY --from=node /opt/node /opt/node
ENV PATH="/opt/node/bin:$PATH" \
    NEXT_TELEMETRY_DISABLED=1

WORKDIR /app

# pnpm comes from the packageManager field of package.json (recent Node versions do not ship corepack).
COPY package.json pnpm-lock.yaml ./
RUN npm install --global "pnpm@$(node -p "require('./package.json').packageManager.split('@')[1]")"
RUN pnpm install --frozen-lockfile

COPY . .
RUN pnpm build


FROM debian:trixie-slim AS runtime

RUN apt-get update \
    && apt-get install -y --no-install-recommends libatomic1 \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --system --uid 10001 --no-create-home --shell /usr/sbin/nologin app

COPY --from=node /opt/node/bin/node /usr/local/bin/node
COPY --from=build --chown=app:app /app/.next/standalone /app
COPY --from=build --chown=app:app /app/.next/static /app/.next/static

ENV NODE_ENV=production \
    NEXT_TELEMETRY_DISABLED=1 \
    HOSTNAME=0.0.0.0 \
    PORT=3000

WORKDIR /app
USER app

EXPOSE 3000

HEALTHCHECK --interval=10s --timeout=5s --start-period=10s --retries=6 \
    CMD ["node", "-e", "fetch('http://127.0.0.1:3000/').then((r) => process.exit(r.ok ? 0 : 1)).catch(() => process.exit(1))"]

CMD ["node", "server.js"]
