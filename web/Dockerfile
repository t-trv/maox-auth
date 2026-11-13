FROM node:22-alpine AS build
# Middleware Next được bundle lúc build nên các biến WEB_* cần cả ở build lẫn runtime (compose truyền qua build.args và environment)
ARG WEB_API_URL=http://api:8010
ARG WEB_SESSION_NAME=maox_core
ENV WEB_API_URL=${WEB_API_URL} WEB_SESSION_NAME=${WEB_SESSION_NAME} NEXT_TELEMETRY_DISABLED=1
WORKDIR /src
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM node:22-alpine
ARG WEB_API_URL=http://api:8010
ARG WEB_SESSION_NAME=maox_core
ENV NODE_ENV=production NEXT_TELEMETRY_DISABLED=1 WEB_API_URL=${WEB_API_URL} WEB_SESSION_NAME=${WEB_SESSION_NAME} HOSTNAME=0.0.0.0 PORT=3000
WORKDIR /srv
COPY --from=build /src/.next/standalone ./
COPY --from=build /src/.next/static ./.next/static
COPY --from=build /src/public ./public
EXPOSE 3000
CMD ["node", "server.js"]
