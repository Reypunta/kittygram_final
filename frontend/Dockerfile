FROM node:22-bookworm-slim AS build
WORKDIR /app

COPY package.json package.json
COPY package-lock.json package-lock.json

RUN npm ci --no-fund --no-audit

COPY . .
RUN GENERATE_SOURCEMAP=false npm run build

FROM alpine:3.22
WORKDIR /app
COPY --from=build /app/build/ /app/build/
CMD ["cp", "-r", "/app/build/.", "/static/"]
