FROM node:22-alpine AS build
RUN npm install --prefix /app playwright-core@1.66.1
FROM alpine:3.23
RUN apk upgrade --no-cache && apk add --no-cache nodejs chromium && adduser -D node
COPY --from=build /app/node_modules /app/node_modules
WORKDIR /app
COPY probe.cjs .
USER node
CMD ["node","probe.cjs"]
