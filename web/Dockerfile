FROM node:22-alpine AS build
# Server Next gọi API trực tiếp (middleware được bundle lúc build nên cần cả ở build lẫn runtime)
ARG API_URL=http://api:8010
ENV API_URL=${API_URL} SESSION_NAME=maox_core NEXT_TELEMETRY_DISABLED=1
WORKDIR /src
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM node:22-alpine
ARG API_URL=http://api:8010
ENV NODE_ENV=production NEXT_TELEMETRY_DISABLED=1 API_URL=${API_URL} SESSION_NAME=maox_core HOSTNAME=0.0.0.0 PORT=3000
WORKDIR /srv
COPY --from=build /src/.next/standalone ./
COPY --from=build /src/.next/static ./.next/static
EXPOSE 3000
CMD ["node", "server.js"]
